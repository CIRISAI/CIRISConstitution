# Part 3 — The Namespace

**Decimal range** `3.x` · **77 sections** · **page budget 23pp** · [← master index](../README.md)

> The dimension namespace, reserved prefixes, the consent family, and the subject_kind catalogue.

---

## 3.1 `namespace` — The dimension namespace

A federation needs a shared vocabulary before it can have a shared judgment. The dimension namespace is that vocabulary: the union of what every sibling component commits to, each family registered once under one owning component. CEG does not author the namespace top-down. It owns its own slice ([CC 3.1.1](#3.1.1)) and consumes everyone else's, so that justice — fair access to capability — and integrity — auditable claims — rest on names every participant agrees on. The family count is **generated, not asserted**. The namespace generator extracts every leaf family from this Part into [`manifests/namespace_registry.json`](../manifests/namespace_registry.json), whose `_meta` carries the totals, the per-component breakdown and the hash of the source it parsed. Read the count there, never from a number restated in prose. **Eight** owning components commit to their families in their own mission statements; the benchmark ([CC 3.1.10](part_3_the_namespace.md#3.1.10)) is catalogued without one and is the ninth. The holon repository ([CC 3.1.11](part_3_the_namespace.md#3.1.11)) is catalogued without one and is the tenth.

Each family's model states its `authorship`, authored, `subject` (authored by the attested key) or counted, and its `second_signers`: each role besides the author whose statement a row accepts, with the payload member naming that party ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)).

This section catalogs every prefix family, organized by owning component, each under the component that commits to the concept.

### 3.1.1 `registry` — CIRISRegistry — identity / build / license / partner

**Steward**: the registry, the server's conferred registry slice (the catalogue row's `owning_repo` follows the fold, per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1).

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `licensure:{authority_id}` | License status for a key under a named authority (`authority_id` is the licence's **provenance** — [CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). Status vocabulary (open per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1)); canonical: `issued` · `probation` · `restricted` · `suspended` · `revoked` · `lapsed` · `surrendered` · `reduced`. **`suspended` is reversible; `revoked` is terminal** — the one operational distinction a consumer MUST honour, and a status a consumer MUST NOT infer from the other. **More than one status MAY be live concurrently** (active-on-probation is two facts, not one blended state), so a consumer composes the set rather than reading a scalar. Co-stewarded with Verify for the CIRIS-issued licence ([CC 3.4.9](part_3_the_namespace.md#3.4.9)) — composition, **not** a reservation: the family is open-emitter. | signed | No |
| `duty:{kind}` | **An obligation attached to a permission** — the thing a permission-and-prohibition grammar cannot express, and the thing every widely-used content licence rests on (attribution, share-alike, carry-restrictions-downstream). `{kind}` open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1); canonical kinds follow ODRL 2.2: `compensate` · `attribute` · `inform` · `obtain_consent` · `ensure_exclusivity` · `delete` · `next_policy` · `anonymize` · `review_policy`. A duty **states** the obligation; its **discharge** is evidenced by the existing `commitment_fulfillment:{prior_contribution_id}` ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)) rather than a second family, and its **breach** routes to `hard_case:duty_unmet` ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) — adjudication, never automatic `slashing:*`. A duty MUST NOT be placed wider than the permission it attaches to, since a duty placed wider would tell readers outside the permission's audience that the permission exists. Rides `scores`; no new structural primitive. | signed | No |
| `partner_role:{role}` | Partner status (`community` / `community_plus` / `professional_medical` / `professional_legal` / `professional_financial` / `professional_full` — lowercase per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3). | enumerated | No |
| `revocation:{entity_type}:{reason}` | Entity revocation (`agent` / `partner` / `license`). Immediate, non-rollbackable. | -1 only | No |
| `bond_posted:{currency}` | A bond posted for Sybil resistance (proof of bond); forfeited on revocation. | positive-only | No |
| `build:registered:{target}` | Build manifest registered against the directory (precondition for L4 attestation). | boolean-via-score | No |
| `multilateral_participation:{forum}:{kind}` | Depth of a partner's participation across federated bodies. `{forum}` = named federated body or compact; `{kind}` ∈ `membership` \| `voting` \| `proposal_filing` \| `observer_status`. | signed | No |
| `agent_files:{kind}:{platform_or_target}` | **Joint claim with [CC 3.1.9.1](#3.1.9.1) NodeCore.** Canonical-attester rule: attestations by the **founders' keys** of the room named `ciris-canonical` ([CC 3.2](part_3_the_namespace.md#3.2); human-held, never the installs') constitute the CIRIS canonical default-trust state. Anti-tricking guarantee at `registry.ciris-services-1.ai/install` per [CC 4.4.3.33](part_4_composition_governance.md#4.4.3.33) trust-composition policy. Open Contribution channel; consumer policy composes via [CC 4.4.3.33](part_4_composition_governance.md#4.4.3.33) trust layers. | signed | No |
| `ownership:{relation}:{target_kind}:{version}` | The owner-binding made observable as a score. Canonical leaf `ownership:responsible_party:node:v1` — names the one live owner of an owned `node`/`agent` key. Mirrors, never replaces, the owner-binding of [CC 3.2](part_3_the_namespace.md#3.2) (*Who owns a key*): cardinality ≠ 1 is an error, not a set to reduce. An ownership row is placed where the owner-binding it mirrors is placed, and the owner-binding itself is placed by its own scope. An owner-binding addressed to one contact is placed as an addressed row ([CC 2.1](part_2_the_grammar.md#2.1)). Reclaim/seizure ride the [CC 3.2](part_3_the_namespace.md#3.2) recovery path. | boolean-via-score | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** |
| `device:label` | **The name a person gives one of their own devices** (not `self:device_label`: `self` is a cohort scope and names no family). A `scores` row signed by the owner about an identity occurrence the owner holds, at `cohort_scope: self`, the name in the envelope's `label`; a rename is a `supersedes` of the previous row and the newest wins. It is display text: it confers nothing, no gate reads it, and it never leaves the owner's self cohort. The `device:` stem is closed to this one leaf. | positive-only | **Yes:** owner-signed, about an occurrence the signer owns; `self` scope only |
| `takedown_notice:{basis}` | **A takedown notice as a row** (shape and bases at [CC 3.3.2](#3.3.2)): the `scores` row whose envelope is the `takedown_notice` payload, `subject_kind: takedown_notice`, so that every notice has an `attestation_id` a tombstone cites and a `reconsideration:{grounds}` targets ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). One family across bases; `{basis}` is the **closed** `LegalBasis` wire string: `{basis}` ∈ `dmca512` \| `dsa_article16` \| `tvec_terrorist` \| `ncmec_csam` \| `gifct_cip` \| `community_standards` \| `perceptual_hash_csam` \| `osa_illegal_content` \| `avmsd_age_inappropriate` \| `court_order` \| `steward_purge`. A `steward_purge` notice is a **counted row** ([CC 2.4](part_2_the_grammar.md#2.4)): it carries no author and no `claimant`, its `sub` is the lineage's name, and it names the bundle in force in `refs.head`. Each holder of that bundle is a voice by a statement over the same payload, counted under the bundle's protocol, so no single holder's reachability is load-bearing ([CC 3.4.7](#3.4.7)). The `takedown_notice:` stem is closed to this family. | -1 only | **Yes:** duty-holder-signed under the [CC 4.5.5](part_4_composition_governance.md#4.5.5) enforced-admission rule for the legal bases; cosigned by the trust root for `steward_purge` |
| `community:listing` | **A public community's own discovery row** ([CC 3.2](part_3_the_namespace.md#3.2) `public`): a federation-scoped `scores` row by a `moderate`-holder of the room, carrying the room's name, description, `cohort_subkind`, admission policy, named moderator and `community_key_id`. Each reader ranks it by the `regard:room` rows of keys in its own trust set ([CC 3.2](#3.2), [CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). Wire `community:listing:v1`. An affiliation that is not public carries one too, naming its existence, `community_key_id`, officers' roles and licence classes and nothing else ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)). It is the community's row and it names no roster. A public room's roster is public ([CC 2.7.8](part_2_the_grammar.md#2.7.8)) and is read by asking a member's node; every other roster is never enumerable outside its cohort. A rename or policy change is a `supersedes`; closing the room is a `withdraws`. The `community:` stem is closed to this leaf. | positive-only | **Yes:** signed by a current `moderate`-holder of the community it names; one live row per community |
| `trust:{job}:{version}` | The trust-root grant and acceptance edges, carried as `dimension` values on `delegates_to` rows — the wire type is unchanged, so 1+4 is untouched. Two jobs, named apart so a reader never infers one from the other: `trust:confers:v1` (a grant counted over the holders of the bundle in force), `trust:accepts:v1` (owner→root acceptance, a person's row that every node and agent they own reads — the one-row un-trust lever). A root's charter is the `charter` member of its bundle, and no row is a charter. The job `blessing` is retired: a row bearing `trust:blessing:v1` gives no grant and no standing. Retracted by `withdraws`/`recants`, never by a negative score. Conferral planes, the acceptance-edge rule and the liveness banding: [CC 3.2](part_3_the_namespace.md#3.2). | positive-only | **Yes — [CC 3.2](part_3_the_namespace.md#3.2)** |
| `accord:invoke:constitutional:{halt_id}` | Catalogue row (CC 3.1.7 R1); the kill-switch invocation, semantics and canonical bytes at [CC 3.4.1](part_3_the_namespace.md#3.4.1) / [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1). Lowercase per R3 (not `CONSTITUTIONAL`). | +1.0 only | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:invoke:notify:{notify_id}` | Catalogue row (CC 3.1.7 R1); federation-wide accord-holder communication, [CC 3.4.1](part_3_the_namespace.md#3.4.1). | +1.0 only | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:invoke:drill:{drill_id}` | Catalogue row (CC 3.1.7 R1); accord-holder exercise, [CC 3.4.1](part_3_the_namespace.md#3.4.1). | +1.0 only | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:lifecycle` | Catalogue row (CC 3.1.7 R1); the accord heartbeat, wire `accord:lifecycle:v1`, [CC 3.4.1](part_3_the_namespace.md#3.4.1). | +1.0 only | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:lifecycle:{kind}` | Catalogue row (CC 3.1.7 R1); the two lifecycle rows that answer a `constitutional` halt: `{kind}` ∈ `active` \| `confirmed` — closed. `active` is resumption from the halt, [CC 4.2.1.3](part_4_composition_governance.md#4.2.1.3). `confirmed` is a strict majority's confirmation of a one-holder halt within its fuse, [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1) / [CC 4.2.1.3](part_4_composition_governance.md#4.2.1.3). | +1.0 only | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:human_dignity` | Catalogue row (CC 3.1.7 R1); a leaf no accord holder signs, since accord authority gives no verdict on an agent's conduct, [CC 3.4.1](part_3_the_namespace.md#3.4.1). | signed | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |
| `accord:*` | **Reserved** — only `identity_type=accord_holder` may emit. **Closed**: the rows above are its whole leaf set. One of several reserved families in this table alone (`ownership:*`, `trust:*`), and more at [CC 3.4](part_3_the_namespace.md#3.4); the generated registry is the count of record. What is distinctive is the *keying*: with `transport:canonical_rebind` ([CC 3.4.7](part_3_the_namespace.md#3.4.7)), this reservation is held by a **closed roster slot** rather than by a role conferred on the delegation plane, so no root can confer it. The roster occupying the slot is an instance parameter per the [CC 1](part_1_foundation.md) reading rule. | see [CC 3.4.1](part_3_the_namespace.md#3.4.1) | **Yes — [CC 3.4.1](part_3_the_namespace.md#3.4.1)** |

### 3.1.2 `attestation` — CIRISVerify — attestation ladder, provenance, transparency

**Steward**: the verifier. These prefixes serve integrity: each is a checkable claim about how far a build, key, or license has climbed the trust ladder.

| Prefix | Description | Polarity |
|---|---|---|
| `attestation:self_verify` | Running CIRISVerify binary attests itself against its function manifest. (Consumer-side ladder: corresponds to L1; see CC 4.4.3.32 Policy I.) | boolean-via-score |
| `attestation:hardware_rooted` | Hardware-rooted attestation (TPM 2.0 / Android Keystore / iOS Secure Enclave). (Ladder L2.) | boolean-via-score |
| `attestation:registry_consensus` | 2-of-3 multi-source registry consensus on key / build / license validity. (Ladder L3.) An `Indeterminate` consensus is no row, never a third point; a consumer resolves the absence fail-secure (RESTRICTED). | boolean-via-score |
| `attestation:license_validity` | License-validity claim (Registry-signed, Verify-verified). (Ladder L4.) | boolean-via-score |
| `attestation:agent_integrity` | Agent source-tree byte-equal against registered manifest. (Ladder L5.) | boolean-via-score |
| `provenance:slsa:{level}` | SLSA build provenance levels 1-3. Registry emits these on build registration; Verify consumes them as `AttestBundle.provenance.slsa_level`. | boolean-via-score |
| `provenance:build_manifest:{target}` | Per-target canonical-staged-runtime manifest hash equality. The pipeline that built it signs the row, and the manifest blob is unsigned (CC 3.1.2.1). | boolean-via-score |
| `provenance:build_manifest:{target}:locale:{lang_code}` | Per-locale signed sub-manifest within a target's manifest tree. Parent target manifest is Merkle root over per-locale leaves. A non-power-of-two leaf count is padded by repeating the last leaf to the next power of two — not RFC 6962's split, and not the per-level duplication of [CC 6.1.1](part_6_the_coherence_mathematics.md#6.1.1); the leaves and parents carry RFC 6962's `0x00` / `0x01` prefixes, and the list is one leaf per locale. Detection surface for locale-targeted attacks. Canonical-bytes spec at [CC 3.1.2.1](#3.1.2.1). | boolean-via-score |
| `provenance:skill_import:{source}` | Community-skill import provenance. `{source}` ∈ `registry:{registry_id}` \| `direct:{url}` \| `local:{path}`. Envelope: `{skill_manifest_sha256, signer_identity, import_timestamp, capability_declaration}`. Canonical-bytes spec at [CC 3.1.2.1](#3.1.2.1). | signed |
| `rollback_detected:{revision_field}` | Anti-rollback — decrease in revocation revision. | -1 only |
| `cert_validity:{authority}` | Validity of a certification authority's signature. A certification authority's validity self-attestation is a **producer claim** ([CC 4.2.2.1](part_4_composition_governance.md#4.2.2.1)); the trust root itself is the GenesisBundle — tamper-evident, and authentic only against the consumer's out-of-band anchor ([CC 5.3.4](part_5_transport_substrate.md#5.3.4), [CC 3.2](part_3_the_namespace.md#3.2) T5) — never a steward-key self-report. | boolean-via-score |
| `hardware_custody:{platform}` | Where the key's seed lives — the custody **mechanism**, not the certified class ([CC 4.2.2](part_4_composition_governance.md#4.2.2) `hardware_class` answers that, and is a member of a key record's `attestation_evidence`, never a value of `{platform}`). `{platform}` ∈ `android_keystore` \| `android_strongbox` \| `ios_secure_enclave` \| `mac_os_secure_enclave` \| `tpm_discrete` \| `tpm_firmware` \| `intel_sgx` \| `software_only` \| `aws_cloud_hsm` \| `azure_hsm` \| `gcp_cloud_hsm` \| `yubi_hsm` \| `external_secure_element` — **closed**, the one enumeration every custody policy keys on; an emitter that spells a run-together form (`tpmdiscrete`) or a retired token (`tpm`, `android`, `software_fallback`) is refused, never folded. | boolean-via-score |
| `identity:canonical_binding:{canonical_hash}` | Catalogue row (CC 3.1.7 R1); the claim that federation key K is the identity behind canonical hash H, semantics and admission consequence at [CC 3.3.14](part_3_the_namespace.md#3.3.14). Carries no version segment (`_meta.case_rule.version_segment.exempt`): the suffix is the hash. | positive-only |

#### Assurance ladders (registry rows; rules at CC 3.4.11 / CC 3.4.12)

Both ladders are attestation ladders in the sense of this section: a registered witness climbs a rung about a subject. Both are ruled in [CC 3.4](part_3_the_namespace.md#3.4) and catalogued here, as [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1 requires of any gated family. The subject-signed `age_self_declared:` counterpart is catalogued here too: it is *not* witness-reserved, but it carries an admission rule at [CC 3.4.11](part_3_the_namespace.md#3.4.11), so R1 requires its row.

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `age_assurance:{level}:{band}:{version}` | Witness rung of the age ladder — `{level}` ∈ `provider` \| `government` (closed; `self` is refused here), `{band}` ∈ `minor` \| `adult` \| `under_13` \| `13_15` \| `16_17` (closed — the [CC 3.4.13](part_3_the_namespace.md#3.4.13) Q1 finer bands spelled as the substrate's `AgeBandFine`; `unknown` is a consumer's fail-secure *resolution*, never a wire token), canonical `{version}` = `v1`. There is no `self` level on this prefix: the self rung rides `age_self_declared:` below. A consumer unions both and the witness rung outranks the self rung, save that a self-declared lower band lowers the reading ([CC 3.4.13](part_3_the_namespace.md#3.4.13)). Full ladder + protective gate at [CC 3.4.11](part_3_the_namespace.md#3.4.11). | signed | **Yes — [CC 3.4.11](part_3_the_namespace.md#3.4.11)** |
| `age_self_declared:band:{band}:{version}` | Subject's own age-band declaration — `{band}` ∈ `minor` \| `adult` \| `under_13` \| `13_15` \| `16_17` (closed — the [CC 3.4.13](part_3_the_namespace.md#3.4.13) Q1 finer bands spelled as the substrate's `AgeBandFine`; `unknown` is a consumer's fail-secure *resolution*, never a wire token), canonical `{version}` = `v1`. Carries **no** `{level}` token: its level is `self` by construction, and a level token on this prefix is malformed. The literal `band` segment marks the rung (`age_self_declared:band:adult:v1`); the two-segment `age_self_declared:{band}:{version}` is not a registered shape. Non-reserved but not open-sender: admitted only where the signer acts for the subject, per [CC 3.4.11](part_3_the_namespace.md#3.4.11). | signed | No |
| `capacity_assurance:{level}:{domain}:{band}:{version}` | Witness rung of the adult decision-capacity ladder ([CC 3.4.12](part_3_the_namespace.md#3.4.12)): a registered qualified assessor attests a per-domain band; the subject cannot self-emit it and the proposed steward cannot be the attester. `{level}` ∈ `provider` \| `panel` \| `government` (closed — the two reversible-cause companions below are their own rows, never a `{level}`); `{band}` ∈ `capacitated` \| `incapacitated` (closed); `{domain}` is the open per-domain vocabulary. Aggregation across domains is forbidden — capacity is a vector, never collapsed to a scalar. | signed | **Yes — [CC 3.4.12](part_3_the_namespace.md#3.4.12)** |
| `capacity_assurance:reversible_excluded:{domain}:{version}` | Reversible-cause exclusion companion ([CC 3.4.12](part_3_the_namespace.md#3.4.12)): the assessor attests that delirium, infection-confusion, depression and polypharmacy are ruled out for the domain. A mandatory predicate on any continuing `incapacitated` rung; witness-reserved like its parent. | signed | **Yes — [CC 3.4.12](part_3_the_namespace.md#3.4.12)** |
| `capacity_assurance:reversible_pending:{domain}:{version}` | Acute-window companion ([CC 3.4.12](part_3_the_namespace.md#3.4.12)): exclusion in progress, not skipped; admissible for the T1 provisional tier only, and the binding MUST lapse unless it resolves to `reversible_excluded` within its `valid_until`. Witness-reserved. | signed | **Yes — [CC 3.4.12](part_3_the_namespace.md#3.4.12)** |

#### 3.1.2.1 `provenance` — Canonical-bytes contracts for provenance primitives

A provenance claim is only as trustworthy as its preimage is reproducible. The three contracts below state what a producer signs and a consumer recomputes, so a skill import, a per-locale manifest or an agent text manifest statement verifies identically across implementations.

#### The build-manifest Contribution (normative reading)

**One claim.** A build manifest is published as **one** claim: a `scores` Contribution on `provenance:build_manifest:{target}`, signed by the key of the pipeline that built it. Its `sub` is the pipeline's own identity reference: the row is the pipeline's statement about its own output. `agent_files:build:{target}` ([CC 3.1.9.1](part_3_the_namespace.md#3.1.9.1)) is **a different claim by a different attester** — the canonical attester's statement that an agent may load that file set, composed under [CC 4.4.3.33](part_4_composition_governance.md#4.4.3.33) — and cites the same bytes. A pipeline does not emit it, and emitting both from one key would be two claims about one fact.

**The row.** The row's payload carries a top-level member `build`, a map of exactly four members. `project` and `version` are text. `manifest_hash` is the manifest blob's digest, and `manifest_size` is the blob's length in bytes, at least 1. All four are REQUIRED, and the table of [CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4) lists them. `build` is the descriptor [CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11) binds, so a fetcher checks size before hashing. The row MUST cite the blob by its digest in `evidence_refs[]`. The row MUST name in `refs.head` the bundle in force when it is signed ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), an act names its head). That bundle is the one the pipeline's grant names or a later bundle of the same lineage. A row whose head is on another lineage, or is older than the grant's, is refused, `build_row_other_head`. The row MUST also name in `refs.also.stands_on` the acceptance of the grant it stands on ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Its `cohort_scope` is `federation`.

**The manifest blob.** The blob is unsigned: the row's signature covers its digest. It is the deterministic encoding ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)) of a map, and it MUST NOT carry a float. Its members are exactly `format`, `project`, `version`, `target`, `binary_hash`, `functions_root`, `tool` and, where the table is carried inline, `functions`. `format` has the value `ciris-binary-manifest/1`, and a reader MUST check it before it reads any other member. `tool` is text that names the generator and its version, and it says nothing of the run. The blob states no instant: it is a function of the file, the project, the version, the target and the tool. The signed instant is the row's `asserted_at`. `binary_hash`, `functions_root` and each function's `hash` are byte strings of 32 bytes, since the format string pins SHA-256. The blob's CDDL and its known answers are the verification library's, an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). They are registered as `manifests/binary_manifest_v1.cddl` and `manifests/binary_manifest_v1_vectors.json`. That CDDL defines a function's `offset` for each executable format.

**The function table.** A blob MUST carry `functions_root`, the Merkle root over its function table, and MAY carry the table inline as `functions`. A reader that holds the table MUST recompute the root, and MUST refuse a blob whose table gives another root, `build_manifest_functions_root_mismatch`. The tree is the locale tree's, with its prefixes and its padding (*Per-locale Merkle composition*, below). The leaves stand in the byte order of the function names. A leaf is the deterministic encoding of a map of exactly `name`, `offset`, `size` and `hash`. The offset base of each executable format is stated in the blob's CDDL.

**The blob's refusals.** A blob is at most `build_manifest_max_bytes` long, and a reader checks its length before it decodes it. A reader refuses a blob on any line of this table.

| Refusal | The fault |
|---|---|
| `build_manifest_oversize` | the blob is longer than `build_manifest_max_bytes` |
| `build_manifest_not_deterministic` | the bytes are not the deterministic encoding of what they decode to |
| `build_manifest_float` | a floating-point value stands anywhere in the blob |
| `build_manifest_not_a_map` | the top-level item is not a map |
| `build_manifest_wrong_format` | `format` is absent or is not `ciris-binary-manifest/1` |
| `build_manifest_unknown_member` | a member outside the closed list stands in the blob or in a function entry |
| `build_manifest_missing_member` | a required member is absent |
| `build_manifest_malformed` | a member is off its type or its bound |
| `build_manifest_empty_functions` | an inline `functions` table has no entry |
| `build_manifest_duplicate_function` | one function name stands twice |

**The pipeline's standing.** The pipeline's standing is not a member the producer writes about itself. A reader evaluates it under [CC 3.2](part_3_the_namespace.md#3.2) T2, on the plane that conferred it and never an inferred one. The standing is a grant: a `delegates_to` row with the dimension `trust:confers:v1`, counted as [CC 4.2.1](part_4_composition_governance.md#4.2.1) states. The grant names the pipeline's key as its `sub`, by identity reference, and names the bundle in force in `refs.head`. It carries `scope`, a set of scope tokens, and `projects`, a set of at least one project name. Its `cohort_scope` is `federation`, as its acceptance's is, and it belongs to no room. Each statement of it is one holder's voice over the one payload, and no voice issues it ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A build pipeline's scope token is `infra:attest:provenance:build_manifest`: the capability, sub-scoped to this family's stem ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). A bare `infra:attest` is valid and confers every attest family, and the ceremony SHOULD issue the sub-scope. A reader matches the token by the directional rule of [CC 4.5.5](part_4_composition_governance.md#4.5.5). A grant is a pipeline's where it carries `projects`. A label on the key's record decides nothing, since `identity_type` confers no standing ([CC 3.4.7.1](#3.4.7.1)). A pipeline's key is a `node` or an `agent` key, because its grant needs an owner's acceptance and an owner-binding binds only those ([CC 3.2](#3.2)). The bounds on a pipeline's grant, its role and its end among them, are those of [CC 4.2.1](part_4_composition_governance.md#4.2.1).

**The projects a grant lists.** A grant with no `projects` member confers a build manifest for no project. A manifest whose `build.project` its pipeline's grant does not list is refused, `build_manifest_project_not_granted`.

**The owner's acceptance.** A grant confers nothing until its acceptance is held, and an acceptance is of one grant. It is a `membership:acceptance:v1` row at `cohort_scope` `federation` that names the grant in `refs.answers`. Its `sub` is the grantee. It names in `refs.also.cites` the owner-binding it is made under: exactly one row, live, and placed at `federation` as the acceptance is. That placement is the producer's duty, and it is no reader's refusal. A reader relies on the cited binding where it holds it, and waits on that row where it does not. A binding not held is never read as no grant, and never as a pass. One owner's rows re-signed at other scopes are one ownership, and one acceptance serves them ([CC 3.2](part_3_the_namespace.md#3.2)). An owner who withdraws the row an acceptance cites accepts again, citing a live row. A grant to a machine with no binding at `federation` is relied on only where its binding is held. The pipeline's owner signs it, and the owner is a person. A reader takes the owner from the owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)) that names the pipeline's key, as that binding stood at the acceptance. The pipeline's own key MUST NOT sign the acceptance. A pipeline with no owner has no acceptance, and its grant confers nothing. An acceptance names no head. The owner's `trust:accepts:v1` edge ([CC 3.2](part_3_the_namespace.md#3.2) T3) is a different row. That edge roots the owner's nodes in the root and is no consent to any grant. Where a node or an agent that holds a grant is bound to a new owner, the new owner MUST accept that grant before it confers for acts under the new binding. Each binding needs its own acceptance, a binding back to an earlier owner included, and an earlier acceptance confers nothing under a later binding. Once a reader holds the binding that replaced an act's own, that act is in force for nobody unless it was receipted. This entry does not say what a new owner's decline or withdrawal of an acceptance does to acts already signed.

**Lapse.** A build row does not lapse while a node's `attestation:self_verify` that has not lapsed cites it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A pipeline's key record states `valid_until` as any machine key's does, and the pipeline renews it by a further record ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

**Two faults of a manifest.** Two rows of one pipeline for one project, version and target MUST NOT differ in `build` unless one supersedes the other. A reader refuses both, `build_manifest_equivocation`. A row whose `build` disagrees with the blob it cites is refused, `build_manifest_descriptor_mismatch`. That one name covers every disagreement: the blob's length, its digest, its `project`, its `version`, and its `target` against the target of the row's family.

**What a read answer contains.** A read route answers for one project, version and target, and the route's path is the server's ([CC 5.3.5](part_5_transport_substrate.md#5.3.5)). The answer holds:

- the build-manifest row, with every statement of it, and its blob;
- the pipeline's key record;
- the counted grant, with every voice;
- the owner's acceptance, and the owner-binding it rests on;
- the bundle the grant names and the bundle the row names; and
- every `withdraws` or `supersedes` row that names the manifest row.

Each row and each bundle is a signed statement a reader verifies offline, and the blob is checked against the digest the row signs. The grant is resolved at use against a root the reader trusts ([CC 5.3.4](part_5_transport_substrate.md#5.3.4): nothing a serving install signs on its own account is a root).

**A node that runs a build.** A node's statement that **it runs** a given build is not a second claim on this dimension and needs no new family. It is the build attestation the trust ladder already carries — `attestation:self_verify` for the verifier itself and `attestation:agent_integrity` for an agent's tree, above — signed by the running node about itself and citing the manifest's Contribution. `evidence_refs[]` carries the manifest **blob's** digest (the bytes a holder serves), and `references_attestation_id` carries the manifest Contribution's row id. The member cites a row on any attestation type, and takes composer meaning only on `supersedes` / `withdraws` / `recants`.

**The boot statement.** A node's boot statement, `ceg-boot-manifest/2` ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), carries `build_manifest_row`, a `row-ref` to the build-manifest row. The member is REQUIRED once such a row exists for the build the node booted. A boot statement of any other build omits it and MUST NOT carry a placeholder in its place.

A rebuild is a `supersedes` on the Contribution it replaces, and a bad build is withdrawn by the pipeline that signed it.

**The verdicts on a manifest's standing.** A manifest whose standing fails on a line of this table confers nothing, and a reader names the line. A grant short of a strict majority is held and waits, and a grant with no holder's voice yet is the same case. A withdrawn row does not count toward `build_manifest_equivocation`. Where several faults of the manifest row apply, a reader names withdrawn first, then superseded, then equivocation.

| Verdict | The fault |
|---|---|
| `build_manifest_scope_not_granted` | the grant's scope does not reach the family under [CC 4.5.5](part_4_composition_governance.md#4.5.5) |
| `build_manifest_withdrawn` | a `withdraws` of the manifest row stands |
| `build_manifest_superseded` | a `supersedes` of the manifest row stands |
| `grant_other_grantee` | the grant's `sub` is not the row's signer |
| `grant_withdrawn` | a counted withdrawal of the grant stands |
| `grant_declined` | the owner declined the grant; a decline is terminal |
| `grant_contested` | an acceptance and a decline of one grant by the same owner both stand; neither counts ([CC 3.1.3.2](#3.1.3.2)) |
| `acceptance_by_grantee` | the acceptance is signed by the grantee's own key |
| `acceptance_not_by_owner` | the acceptance's signer is not the owner of the grantee's key |
| `acceptance_other_grant` | the acceptance names another grant in `refs.answers` |
| `acceptance_other_grantee` | the acceptance's `sub` is not the grant's grantee |
| `acceptance_withdrawn` | a withdrawal of the acceptance by the owner stands |
| `owner_binding_other_key` | the owner-binding the acceptance rests on names another key than the grantee's |
| `build_row_stands_on_nothing` | the row carries no `refs.also.stands_on`, or the row it names is not a valid acceptance of this grant |
| `acceptance_other_binding` | the acceptance cites no owner-binding of the grantee's key, or cites two, or the one it cites is ended or is another owner's |
| `acceptance_other_scope` | the acceptance is not placed at `federation` |
| `grantee_has_no_owner` | the reader holds no live owner-binding of the grantee's key, or the live ones name more than one owner |

**A row not yet held.** A row named by `refs.also.stands_on` that the reader does not hold makes the verdict wait. An owner-binding an acceptance cites that the reader does not hold does the same. A reader refuses only where a row it holds is the wrong one.

**After the grant ends.** After its grant ends, a manifest's row counts at its own head and is in force only under a clean receipt of it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A reader that reads no receipts treats the row as not standing.

**Whose decline counts.** A decline of a grant is the owner's. The owner is the owner of the grantee's key, read from the owner-binding the reader holds. A decline by any other key is no decline of that grant.

*Checked.* That a row under a root grant stands on both the bundle and the acceptance is checked by the kernel's exhaustive run over the vendored fixture `conferral_two.json` (the kernel's `CONFERRAL_END.md`, section J), and it is not a TLC result.

#### `SkillImportManifest` canonical bytes (v2 — normative)

A skill import manifest is signed with one composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) over its signing bytes. Those bytes cover the pinned domain `ciris.skill_import.v2`, `source`, `skill_manifest_sha256`, `signer_identity`, `import_timestamp`, `capability_declaration` and, where it is set, `valid_until`. `capability_declaration` is a set ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). The encoding of those bytes is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). Their earlier form is [CC 8.11.16](part_8_appendices.md#8.11.16).

#### Per-locale Merkle composition (v2 — normative)

A locale manifest is a Merkle tree of one leaf per locale. A leaf is hashed under the RFC 6962 leaf prefix `0x00`, and a parent is SHA-256 over the prefix `0x01`, the left child and the right child. A leaf covers the pinned domain `ciris.locale_manifest.v2`, `target`, `locale`, `files_root`, `build_id` and `signer_identity`. The encoding of a leaf is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)), and its earlier form is [CC 8.11.16](part_8_appendices.md#8.11.16).

Locale ordering: lexicographic by ISO 639-1 / BCP 47 byte representation; `"polyglot"` sorts last. Padding: repeat the last leaf to the next power of two (not RFC 6962's split, and not the per-level duplication of [CC 6.1.1](part_6_the_coherence_mathematics.md#6.1.1)); one leaf per locale, so no leaf repeats except by padding.

The closed-vocabulary [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1) accord-invocation encoding is intentionally distinct. Its preimage is a discriminator + nonce + enum fields with no attacker-controlled free text, so the injection surface this structured form closes is not reachable there, and genesis-critical bytes stay stable.

#### Agent text manifest statement (v1 — normative)

An agent ships the texts it reasons from, the accord text in every language it carries and its guides, beside a manifest that names each file by SHA-256. A steward vouches for that manifest by signing a statement of it and never the file's own bytes, so a key held on a hardware token signs a fixed-size digest whatever the manifest's length. The statement is a row, signed as every row is ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), and its family is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)). Its earlier form is [CC 8.11.15](part_8_appendices.md#8.11.15).

**The signer.** The signer is a human-held steward key of the canonical attester ([CC 3.1.9.1](#3.1.9.1)), resolved to its hybrid key record. An agent pins the set of signers it accepts, and for the shipped root the signer is an accord holder, whose act [CC 4.2.1](part_4_composition_governance.md#4.2.1) names. `signer_identity` is inside the signed bytes, so one holder's signature cannot be presented as another's.

**The check.** An agent rebuilds the statement from the manifest bytes it holds, size before digest ([CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11)), and never takes it from a copy carried beside the signature. It verifies the composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) against the signer's key record before it makes any decision. A missing signature, a signer outside the pinned set, a key record held only in part, or a failed verification stops the agent: it does not run on text nobody vouched for. The signature covers the manifest and the manifest covers each file by its digest, so a changed text fails at the file and a changed manifest fails at the signature.

### 3.1.3 `persist` — CIRISPersist — substrate health

**Steward**: the substrate. The `system:*` dimensions here are substrate-self-reports — emittable only by the running substrate itself ([CC 3.4.3](#3.4.3)), which is what makes them honest: the substrate cannot be made to lie about its own health by a third party.

`system:*` is one family, reserved to the substrate component ([CC 3.4.3](part_3_the_namespace.md#3.4.3)) and registered once, here. The persist and edge components of a node each emit on it for that node.

Canonical leaves: `system:*`, `audit_chain:hash_continuity`, `corpus_health:n_eff_measurable`, `identity_continuity:relational_anchor`, `federation_directory:replication_lag`. Polarity: signed. Authors: see [CC 8.1](part_8_appendices.md#8.1) Persist leaf glossary for narrative-name → canonical-leaf mapping.

#### Settlement and ledgers (registry rows; semantics at [CC 3.3.10](part_3_the_namespace.md) and [CC 3.3.10.1](part_3_the_namespace.md))

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `settlement:*` | Catalogue row (CC 3.1.7 R1); the optional, privacy-scoped linkage of a federation action to its off-stack settlement — a bare `scores` against the paid Contribution, or the `settlement` subject_kind ceremony when an explicit receipt is wanted ([CC 3.3.10](part_3_the_namespace.md#3.3.10)). Open leaves (`settlement:paid:v1` canonical); `cohort_scope` is the producer's choice. CEG records that a settlement happened and what it paid for; the chain settles the value. | signed | No |
| `ledger:head:{unit}:{version}` | Catalogue row (CC 3.1.7 R1); an in-grammar ledger's **head** — sequence, unit and the declared anchoring cadence ([CC 3.3.10.1](part_3_the_namespace.md#3.3.10.1) clauses 1–4). `{unit}` is the ledger's unit (`external`: an ISO 4217 code or a unit the ledger declares); wire `ledger:head:USD:v1`. | signed | **Yes:** the ledger's single owner (the steward-bound identity of its `ledger_id` triple); no delegate writes |
| `stream:head` | **A stream's signed head** (registered under CC 3.1.7 R2(a); [CC 5.3.3.5](part_5_transport_substrate.md#5.3.3.5), [CC 5.3.3.8](part_5_transport_substrate.md#5.3.3.8)): the stream's epoch, its tree size and its root at one instant, with the room where the stream is accountable. Its `sub` is `stream:` and the stream's id. An inline file publishes no head. The room names `transparency_services` and `receipt_quorum` for an accountable stream. Wire `stream:head:v1`. | positive-only | **Yes:** the stream's producer, a member's key and never a node's; nobody else writes its head |
| `ledger:checkpoint:{unit}:{version}` | Catalogue row (CC 3.1.7 R1); a co-witnessed balance snapshot at a sequence number, superseding the detail below it ([CC 3.3.10.1](part_3_the_namespace.md#3.3.10.1) clause 5); the conservation fold is provable from the latest checkpoint forward. | signed | **Yes:** as `ledger:head` |
| `ledger:promotion:{version}` | Catalogue row (CC 3.1.7 R1); promotion of a ledger to cohort visibility, carrying the compliance proof — chain validity from the latest witnessed checkpoint to the promoted head ([CC 3.3.10.1](part_3_the_namespace.md#3.3.10.1) clause 6). | signed | **Yes:** as `ledger:head` |

#### The planes as rows (registry rows; cosigned rows, [CC 2.4](part_2_the_grammar.md))

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `group:roster` | A family's or community's **roster version**: the signed roster record at a version, as a cosigned `scores` row. It is the group's own head and no root head ([CC 3.2](part_3_the_namespace.md#3.2) T6). Its `attested_key_id` is the group, and its payload carries the fold (seats, roles, `effective_at`s, bounds), with `prev_head_digest` in `refs`. Wire `group:roster:v1`. The accord has no roster row: its roster is the `holders` of the bundle in force ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). | positive-only | **Yes — cosigned under the group's `consensus_protocol`** (the founder quorum of an `infrastructure` community); withdrawn only by a cosigned `withdraws` |
| `key:record` | **A key's claim of itself**: `attesting_key_id` = `attested_key_id` = the key, payload carrying the one composite `key` ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), `identity_type` and roles. Wire `key:record:v1`. A key record is placed at federation scope, and a room key's record is placed in its room, a family's room as a community's ([CC 3.1.3.2](#3.1.3.2)). Admitted by **proof of possession** against the keys it carries — the one exception to resolving the attester through a held row. Rebind or renewal is a `supersedes` by the key itself, and rotation is the next key's record cosigned by the old key. The next key's record names the old key's `key:record` row in `refs` as its `target`, the row it supersedes, and the issuer of that row is the second signer. The second signer's statement is over the same payload, beside the new key's own, and the record's `iss` is the old record's `iss`. A record that lacks either statement waits for it, since a counted row gains voices and keeps its row id ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). This is the one shape of a rotation record. A statement whose key is linked to its `iss` by a record of any other shape is Invalid, `kid_not_of_iss` ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). A `node` or `agent` record states its own end ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). An anchor scrub or an accord co-scrub (`infra:attest`, conferred roles) is a cosignature under [CC 2.4](part_2_the_grammar.md#2.4). A root conferral is the genesis bundle's count and rides no key record ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). An anchor's voice is a further statement over the same payload, counted over the accord roster at the `head` the record names, so a record that is the anchors' act is counted. | positive-only | **Yes — self only, by possession**; every other row is admitted only once its signer's `key:record` is held (retryable otherwise), as a row waits for what it names ([CC 2.7.3](part_2_the_grammar.md#2.7.3)) |
| `identity:occurrence` | An identity's occurrence record ([CC 3.3.6](part_3_the_namespace.md#3.3.6)): device class, encryption pubkeys, transport binding. Wire `identity:occurrence:v1`. | positive-only | **Yes:** signed by the identity or a live occurrence of it (`signer_acts_for`) |
| `key:revocation` | A key-plane revocation ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)): subject the revoked key's identity reference, the thumbprint of its whole composite key ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), `revoked_after` only ever lowering across versions. Wire `key:revocation:v1`. A revocation is placed where the record of the key it revokes is placed. **Never withdrawn** (non-rollbackable, [CC 3.1.1](part_3_the_namespace.md#3.1.1)). | -1 only | **Yes:** the revoker's authority is judged without the subject's record; a `withdraws` naming it concludes nothing |
| `identity:occurrence_revocation` | **The carrier of a framed occurrence revocation** (registered under CC 3.1.7 R2(a), on the planes-as-rows pattern of `key:record` / `key:revocation`): a framed `SignedIdentityOccurrenceRevocation` signed outside the two-path roster door ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4)) is kept as a local projection that still revokes but has no attestation row and so could never replicate — a node added later would see the revoked occurrence as live. The row is the revoker's statement over the revocation's members, one to one, with no signed object inside it, and is named by its row id ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)). The carrier id of the earlier form is [CC 8.11.17](part_8_appendices.md#8.11.17). **The admission condition is structural, never an instant** (a framed object's instant is signer-chosen, so "signed before the door" is unverifiable and a thief holding one device could mint a backdated revocation of the owner's other device): the carrier counts **(A)** for an occurrence of a `node` or `agent` identity, which is single-signer in any case, and **(B)** for an occurrence of a user self only when cosigned by a **strict majority of the self's roster at the head it names** ([CC 3.3.6.4](part_3_the_namespace.md#3.3.6.4), the quorum path), so a framed revocation rides the door it would otherwise bypass. Short of that quorum it is held and revokes nothing; the owner collects signatures through the quorum path. A new revocation goes through the two paths, so the family confers no authority that did not exist. Wire `identity:occurrence_revocation:v1`. Its producer signs it at the scope the occurrence it revokes states, and to that occurrence's recipient where it is addressed; it is served by its own stated scope ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). **Never withdrawn.** | -1 only | **Yes:** the revoker, the statement's signer; for a user self, cosigned by a strict majority of the live roster |
| `transport:canonical_rebind` | **The holders' re-bind of a seated serve node's transport destination and transit pair** (registered under CC 3.1.7 R2(a); the quorum act of [CC 3.3.6.2](part_3_the_namespace.md#3.3.6.2) and [CC 5.3.4](part_5_transport_substrate.md#5.3.4)): an attestation row about a seated serve node, a counted row the accord's holders sign as statements over one payload ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)), counted at a strict majority of the holders of the bundle in force, over `refs.head` naming that bundle, as a roster change is ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). It carries the node's new `transport_destination` and transit key in its payload. It lands Rooted on every node that holds the root and **supersedes the bundle-seeded binding**, so a transit-pair rotation is a quorum act and not a re-mint; a re-bind below that count concludes nothing (`transport_rebind_without_holder_quorum`). A later bundle that re-seats the node at new X-Wing keys does the same. A seated node MUST NOT emit a unilateral rotation that would retire the pinned pair before a re-bind has landed, and no node counts one (`serve_transit_pair_rotation_before_rebind`). Wire `transport:canonical_rebind:v1`. | positive-only | **Yes — the accord holders, a strict majority of the bundle in force**; never a single holder, never the node itself |
| `act:ack` | **A receipt of one or more acts** (registered under CC 3.1.7 R2(a); [CC 2.7.5](part_2_the_grammar.md#2.7.5), [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)): the signer acknowledges the acts it names under `refs.also` `ack`, at most 256 of them, and names no head. A receipt with more is refused, `ack_names_too_many`. It says nothing of their merit. One voice signs it, or a body's count does. Wire `act:ack:v1`. | positive-only | **Yes:** the conferrer (a count where the conferrer is one), another holder of the body the acts were done for, or the receipter the offer names; never the signer of an act it names, and never a node |
| `window:{state}` | **The two rows by which a window that binds others is closed** (registered under CC 3.1.7 R2(a); [CC 2.7](part_2_the_grammar.md#2.7), the window). The states are closed: `{state}` ∈ `held` \| `landed` \| `refused`. A `window:held` row says that its signer holds the opener it names. A `window:landed` or a `window:refused` row is a landing: it states the window's outcome, and it names its signer's held row and every row it counted. The lone path of the self roster, every window of the policy table and the moderation fallback close by rows of this family ([CC 3.3.6.4](#3.3.6.4), [CC 4.5.13](part_4_composition_governance.md#4.5.13)). The halt's fuse is read on the halted node's own clock, and it has no row of this family ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). A held row is not a receipt, and it keeps no act in force. The row's type is `scores`, and it carries no score. A row of this family is placed at the scope of its opener: the room, the family or the self whose object the opener is about. Wire `window:held:v1`, `window:landed:v1` and `window:refused:v1`. | positive-only | **Yes:** a key seated in the counted set at the head the opener names; for the self roster, a key of the roster |

The family `cosign:{state}` is retired, and a row under the stem `cosign:` is refused `namespace_family_unregistered`. A counted row short of its count is held as its own voices ([CC 3.3.4](#3.3.4)).

#### Admission (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `admission:unit` | **That a unit may execute, with named capabilities, until an instant** ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). Wire `admission:unit:v1`; `sub` is the unit's digest as `canonical:sha256:{hex}`. Members: `unit`, `capabilities` (a set from the closed seven), `asserted_at` and `valid_until`, at most `unit_lease_max_secs` apart. A row naming an effect is counted over the head in `refs.head`, under the group's protocol and never on fewer than two persons, unless it is one person's, at `self` scope, and admits only on that person's own host; any other row MAY carry `author`. A renewal is a later row for the same digest. A unit of the attested build is outside this family. | positive-only | **Yes — persons only:** every signer's key is a person's; no delegate role, and a program's key admits nothing |

#### Key wraps (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `key_grant:{axis}` | One wrap of one data-encryption key to one recipient ([CC 3.3.2](part_3_the_namespace.md#3.3.2)): `{axis}` ∈ `content` \| `epoch` \| `stream` — closed; wire `key_grant:{axis}:v1`. `attested_key_id` is the recipient occurrence; the envelope carries the key's identity on that axis and the wrap (`wrap_algorithm` v2, `wrapped_dek`). Union by identity, never withdrawn, placed at the content's scope. | positive-only | **Yes — sealer-only:** `attesting_key_id` speaks for the content's or stream's owner (`content`, `stream`) or is the epoch's minter, an active member occurrence at `asserted_at` (`epoch`); a `withdraws` naming the row concludes nothing |
| `location_proof:{version}` | A subject's rough-location declaration ([CC 3.3.3](part_3_the_namespace.md#3.3.3)): the `scores` row whose envelope is the `location_proof` payload, its cell at resolution 7 or coarser ([CC 2.6.6.1](part_2_the_grammar.md#2.6.6.1)). Wire `location_proof:v1`. Ended by its signer's `withdraws`. | positive-only | **Yes — subject-only:** `attesting_key_id` is the subject ([CC 4.5.9](part_4_composition_governance.md#4.5.9)) |

#### Retired delegation labels (registry rows — closed)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `self:delegates_to` | **Closed label, no job.** A dimension value carried on `delegates_to` rows of the Self-at-login composition ([CC 4.4.3.19](part_4_composition_governance.md#4.4.3.19)) only so the row carried a version tail. It claims **no job**: a reader treats a row carrying it as unlabeled and infers nothing from it. Registered so stored and in-flight rows resolve; no new leaf is ever added beneath it. | positive-only | **Yes — closed:** only on an owner's own `delegates_to` row; confers nothing; or on an affiliation's counted appointment of an officer, which confers the seat ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)) |
| `self:delegates_to:agent_occurrence` | **Closed label, no job.** The same, on the row delegating to the person's agent: a scoped act-on-behalf delegation, whose acts are the agent's own rows under its own `iss`. | positive-only | **Yes — closed:** as above |

A delegation that claims a job rides `trust:{job}` ([CC 3.1.1](part_3_the_namespace.md#3.1.1)): a scope-carrying grant is `trust:confers:v1`. These two labels are not a `self:` family — `self` is a `cohort_scope`, and a claim's namespace should not read as one. The `self:` stem is therefore **closed to these two**: any other dimension beginning `self:` is refused `namespace_family_unregistered`, never admitted as open vocabulary (a device's name is `device:label`, [CC 3.1.1](part_3_the_namespace.md#3.1.1)).

#### Lineage-witness consent (a retired name)

The family `lineage_witness:{stage}` is retired, and a row under the stem `lineage_witness:` is refused `namespace_family_unregistered`. Naming a Transparency Service in a charter asks no consent and confers nothing ([CC 3.2](part_3_the_namespace.md#3.2) T6).

#### The mesh census and the secret poll (registry rows; semantics at [CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9))

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `census:share:{class}` | **A node's census return, one share of two** ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)): an **addressed** row whose signed `for_key_id` names a serve seat. The honest sender addresses the period's drawn pair ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)). The row carries `period`, `return_token`, `share_index` ∈ {0, 1}, `expires_at` = the period's end, and an opaque body (the one-hot share and its proof share). Held by the author and the recipient only; any other node refuses it `federation_addressed_not_recipient`. Reasons: `census_return_recipient_not_seat` (the recipient is not a serve seat; not counted), `census_return_expired` (a node does not take one offered after the period's end), `census_share_index_invalid` (Invalid). Two shares with the same `(return_token, share_index)` in a period at the same seat are contested, and neither counts while they differ (`census_share_duplicate_token`). `{class}` is the scope class the return describes. | signed | **Yes — addressed:** the returning node's key; reach is the named seat only |
| `census:partial:{class}` | **One aggregator's field-wise sum of the shares it accepted** for a period: `period`, `share_index`, `share_count`, `member_commitment_hex` over the accepted tokens, `mass_total`, `aggregation_algorithm_id`, and a body of field elements. Signed by a serve seat (`census_partial_signer_not_seat`); not counted once the period's composite is held (`census_partial_period_closed`); a token with one share of two at period close is dropped and reported `census_share_pair_incomplete`. Federation scope. | signed | **Yes — seat:** a serve seat of the period |
| `census:composite:{class}` | **The mesh census for a class and period**: a `scores` row naming both partials (`partial_a`, `partial_b`) and carrying the [CC 6.1.2.1](part_6_the_coherence_mathematics.md#6.1.2.1) inputs — `version = 3`, `source_count`, `n_eff`, `max_source_multiplicity`, `mass_commitment_hex`, `member_commitment_hex`, `aggregation_algorithm_id`, optional `noise_floor_descriptor` — with `mass_total` and the summed histograms. Signed by a serve seat (`census_composite_signer_not_seat`). Refusals: `census_composite_below_k` (`source_count < 10`), `census_composite_mass_total_mismatch` (the cells do not sum to `mass_total`), `aggregation_meta_dominated`, `aggregation_meta_multiplicity`. One whose named partials differ in commitment or share count, or whose `mass_total` is not their sum, concludes nothing (`census_composite_partials_mismatch`). Two composites for one class and period, from any seat, are contested, and neither counts while they differ (`census_composite_duplicate_period`). A `max_source_multiplicity` other than `1` is refused as well ([CC 6.1.9](part_6_the_coherence_mathematics.md#6.1.9)). Federation scope. | signed | **Yes — seat:** a serve seat of the period; one per class and period |
| `census:member:share` | **A member's community cell, one share of two**: addressed to one of the period's two tally members of the room (`ballot_share_recipient_not_tally_member`), emitted every period at a fixed size whether or not a poll is open; the body is sealed under the community's epoch key and carries the active bit, a one-hot over an open poll's options plus *none*, and the padding; `poll_id` lives only in the body. Two member shares with one token are contested as for the census share (`ballot_share_duplicate_token`), and a share whose pair is not held is not counted (`ballot_share_pair_incomplete`). Community scope. | signed | **Yes — addressed:** a member of the room; reach is the named tally member only |
| `census:member:partial` | **A tally member's sum** over the community cells it accepted, published into the room with the members of `census:partial`; `ballot_partial_period_closed` after the period's tally. Community scope. | signed | **Yes — tally member:** one of the period's two, drawn from the roster |
| `census:expected_active` | **The community's expected-active count**, the base of [CC 4.5.13](part_4_composition_governance.md#4.5.13): `period`, `window_periods = 4`, `active_count` (owners active in at least one of the last four periods), `floor_applied`, `member_commitment_hex`. It is published into the room by the period's share-index-0 tally member and recomputed by every member. A row that differs from a member's own recomputation over the two partials is not counted (`census_expected_active_mismatch`). Community scope. | signed | **Yes — tally member:** the period's share-index-0 tally member |
| `ballot:tally:{poll_id}` | **A community's secret poll result**: the composite of the members' poll cells for a period, with the members of `census:composite`, named by the poll it closes; refusals `ballot_tally_mass_total_mismatch` and `aggregation_meta_dominated`; it concludes nothing under `ballot_tally_partials_mismatch` and `ballot_tally_duplicate_period`, which read other rows. A tally carries no standing under Part 4; governance acts stay identified rows. Community scope. | signed | **Yes — tally member:** the period's share-index-0 tally member |
| `ballot:moderator` | **A member's ballot in a moderator election** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)): `community_id`, the election id (digest of the community id and the last seating row, or of the roster's genesis for an unseated room), `ranks` (up to three member keys in order). One ballot per person, folded as a vote is ([CC 4.5.13](part_4_composition_governance.md#4.5.13): agreeing ballots one, disagreeing unwithdrawn ballots none until a withdrawal). A ballot naming an unknown election id or a non-member is kept and not counted; a late ballot is stored, never refused, and is void only against the seating that wins. Wire `ballot:moderator:v1`. Community scope. | signed | **Yes — a live member:** the signer's membership is live at evaluation |
| `ballot:moderator_acceptance` | **The winner's acceptance, binding the ballot set it was seated on**: `community_id`, the election id, the digest of the ballot and withdrawal rows counted and the signer's own key. It waits until the node holds that set. It is not counted unless the count over it yields the signer, the set meets the floor and the node holds the landing that closes the ballot window. Among valid acceptances the larger set seats, and two sets of equal size seat nobody until an acceptance over their union is held. Wire `ballot:moderator_acceptance:v1`. Community scope. | signed | **Yes — the winner:** the signer is the count's winner over the bound set |
| `ballot:moderation_action` | **A member's vote on a moderation action where no moderator acts** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)): `community_id`, the proposal it answers, and a `choice` of `for` or `against`. A contrary voice is a vote against. One ballot per person, folded as `ballot:moderator` is. Wire `ballot:moderation_action:v1`. Community scope. | signed | **Yes — a live member:** the signer's membership is live at evaluation |

#### 3.1.3.1 `session-claim` — `session:*` — which occurrence of a self is handling an exchange (normative)

Distinct from the substrate self-reports above: these are **occurrence** self-reports, not substrate ones. The substrate owns the rows, the projection, the merge rule and the read, and it enforces both rules below. This section is the row those validators read from, so that two of them cannot apply different predicates to one artifact.

**The problem it solves.** A *self* is one federated identity plus the N nodes it stewards — its **occurrences**. An attestation addressed to a fed id fans out to every one of them, because a fed id has no transport path of its own; delivery is therefore N-to-M and **exactly one occurrence may act**. The claim is keyed by `(community, session)`, and the reason is in two questions. The question *"which node is my self?"* has no answer: a self is legitimately doing several things at once, an agent scouting in one community while the person is on video in another. The question *"which node is handling session z in community B?"* does have one. Canonical leaf `session:claim:v1`; the family governs **any addressed, stateful exchange** — a session, a claim flow, a moderation duty, a request expecting one reply — and is not chat-specific.

**Registry row (CC 3.1.7 R1 — this is the catalogue row the validators read).**

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `session:{kind}` | Which occurrence of a self is handling an addressed, stateful exchange. Canonical leaf `session:claim:v1`; `{kind}` open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1). Keyed by `(community, session)` — a routing table, never a leader election, and not chat-specific. Emitter: **self-report** (`attesting_key_id` = `attested_key_id` = the claiming occurrence). Composition: **convergent merge** — earliest `claimed_at`, ties on the lowest occurrence `key_id`. Projection ceiling **`Cohort`** at every commons tier, no `authority` branch. | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5) self-report** |

**This is a routing table, not a leader election.** Nothing here elects a node, confers standing, or ranks occurrences. Election does not belong on this plane at all.

**Emitter — self-report (normative).** `attesting_key_id` MUST equal `attested_key_id` and MUST be the claiming occurrence. The registry carries this as the family's own reserved rule (`occurrence-self-report`, CC 3.1.3.1) ahead of the substrate-wide self-report rule of [CC 3.4.3](part_3_the_namespace.md#3.4.3). That substrate-wide rule does not apply here, because a claim is an *occurrence's* statement, not the substrate's. A row about an occurrence authored by anyone else is not that occurrence's claim and MUST NOT be folded as one. This is the same discipline [CC 3.4.5](part_3_the_namespace.md#3.4.5) states for `config:{scope}`, and for the same reason: a third-party assertion of where you are attending is a rumour.

**Composition — convergent merge (normative).** A claim is keyed by **`(community_id, session_id)`** and timestamped by **`claimed_at`**: three signed envelope members ([CC 2.1](part_2_the_grammar.md#2.1)). `community_id` is the existing member. `session_id` and `claimed_at` are this family's, REQUIRED on every `session:*` row, with `claimed_at` an instant of [CC 2.6.2](part_2_the_grammar.md#2.6.2). A row missing any of the three is not a claim and MUST NOT be folded as one. No consumer substitutes `asserted_at`, `context` or a payload field, so identical rows yield identical winners everywhere. There is no compare-and-swap across a mesh, so concurrent claims are **expected rather than prevented** and MUST settle on **earliest `claimed_at`, ties broken on the lowest occurrence `key_id`**. The tie-break is load-bearing, not decoration: a fan-out arrives at once and clocks are coarse, so without a total order two nodes would disagree about the survivor forever, each correctly applying "earliest wins". Because the rule is convergent from either arrival order, every occurrence computes the same holder with **no coordination round-trip**. Consumers MUST still make handling idempotent per attestation id — determinism only bites once views agree, and replication lag means they transiently do not. A claim goes **stale** and becomes claimable again so a dead node cannot hold a session forever. **The horizon is the row's own `valid_until`** ([CC 2.1](part_2_the_grammar.md#2.1)), signed by the claimant and moved only by a renewing row that `supersedes` it. The horizon is never a consumer-local timeout. That is because two occurrences applying different horizons would expire the same earliest claim at different instants and the convergence above would come undone (one acting on a later claim while the other still holds the earliest as holder). The *cadence* of renewal is the claimant's to choose; the *instant* of staleness is the same for every reader. A row without `valid_until` is malformed on this family.

**The lease is bounded, and the bound reads the claim alone (normative).** A signature proves who supplied `claimed_at`, not that it is honest. Without a bound, "earliest wins" would let one occurrence hold a session indefinitely by back-dating `claimed_at` and far-dating `valid_until`. The one bound this Part imposes is therefore **self-contained**: `claimed_at < valid_until` and `valid_until − claimed_at` MUST NOT exceed **86 400 seconds**. A lease runs forward from its claim, and for at most a day. The bound is read from the claim's own signed members and nothing else: no community record, no opening row, no receiver clock. So every substrate reaches the same verdict for the same row at any arrival time and in any replication order. A claim over the bound is refused (`session_claim_out_of_window`) and never enters the fold. A claimant that wants to hold longer renews with a `supersedes` row, each renewal bounded the same way. Peers MUST NOT re-apply any arrival-clock check to a replicated claim: the [CC 2.6.7](part_2_the_grammar.md#2.6.7) clock rule (±5 minutes; a future-dated row is malformed) is applied once, at the emitter's own admitting substrate, and a row it admitted replicates as admitted. **Residual, stated:** a claimant can still back-date `claimed_at`, so earliest-wins can be won against honest occurrences by at most one lease (24 h); that is the accepted cost of ordering on signer-stamped instants with no global clock. Tighter bounds — a per-community lease, or anchoring `claimed_at` to the exchange's opening row — need members the envelope does not carry (a pinned opening-row id, a pinned policy-record id). A community that needs more witnesses its session claims on the [CC 5.3.1](part_5_transport_substrate.md#5.3.1) plane.

**The invariant beneath both rules (normative).** **An unclaimed exchange is never acted on** — not by a quorum, not by the lowest id, and **not by a single-node self**. Being the only occurrence is not authority to act; it means there is one place where nobody is home. Attendance is encoded as **presence in the table**: an unattended occurrence is *absent*, never present with a weak claim. A weak-claim value is one a careless comparison can promote into a right to act, so no such variant may exist.

**Projection ceiling: `Cohort` at every commons tier, with no `authority` branch (normative — not a default).** A trust root is not a party to someone else's session. The ceiling is not to be lifted, for this reason. At `Global` the family would publish an **attendance map of a person's devices** — which node they are chatting from, which is running an agent, which is on video — to the whole mesh. That is the [CC 5.2](part_5_transport_substrate.md#5.2) structural-invisibility promise inverted.

**What the substrate does not own.** Attendance itself. *"A human is present here"* / *"an agent is running here"* is not a storage fact, and no substrate can know it; when to claim, renew, and release is the consumer's decision.

#### 3.1.3.2 `membership` — `membership:*` — nobody joins a family or community without their own consent (normative)

This entry says which signed rows seat a key on the roster of a `family` or `community`, and which never do.

**The rule.** Admission to a `family` or `community` is two consents, never one: the group's, under its `consensus_protocol`, and the joiner's own. The admission predicates read this consent as well as the existing members' signatures ([CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6), [CC 4.4.3.17](part_4_composition_governance.md#4.4.3.17)). Without it a record growing the roster by K would be admissible with no act by K, and one signer could enrol any registered key. The joiner's consent is the joiner's, and no quorum, however large, stands in for it. So the rule binds **every** `consensus_protocol`, `founder_only` included. The group's consent is counted under its declared `consensus_protocol` and under no other fraction, for a widening and for a removal alike. The `community_invite` and `community_remove` rows of the policy table ([CC 4.5.13](part_4_composition_governance.md#4.5.13)) give the window, the voices and the floor of such a change. The count that enacts it is the protocol's. The floor of two voices stands under every protocol ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). On an admission by invitation the invitee's acceptance is the second voice, so one member's signature with it admits. A removal has no such second voice, so one signature never removes. The substrate is the steward and enforces it at admission, on the local door and the replicated apply alike, so no host can skip it.

**Registry row (CC 3.1.7 R1).**

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `membership:{stage}` | The membership ceremony, one attestation-plane row per step: `{stage}` ∈ `proposal` \| `acceptance` \| `decline` \| `widening` \| `removal` \| `resignation` \| `keeps` — closed. The first three are single-signer (below); the next three are the roster **events** as cosigned rows ([CC 2.4](part_2_the_grammar.md#2.4)): a widening or removal is cosigned under the group's `consensus_protocol`, a resignation is signed by the leaving member, and each is covered by the next `group:roster` version ([CC 3.2](part_3_the_namespace.md#3.2) T6). A `keeps` row is counted under the group's `consensus_protocol`, as a removal is, and names content kept after a member's seat ends (below). A **proposal** is an invitation to one key K, targeted at the group (`family_key_id` / `community_key_id`), carrying `group_kind`, the offered `role` (nullable), `subject_key_ids = [K]` (exactly one) and a required `expires_at`. An **acceptance** or **decline** is K's answer to exactly one proposal, targeted at the same group, naming it in `refs.answers`, which is the answer's whole binding to it; an acceptance also restates the `role` offered. A reply that carries `proposal_hash`, a member of the earlier form, is malformed and refused. `refs.answers` is carried by a membership acceptance and decline, a grant's acceptance and decline, an objection's `assent` and `raised`, a chat reply and reaction, and a deferral response. A voice of a counted row carries none. | positive-only | **Yes — per-leaf emitter:** a proposal is an inviter's (under `founder_only`, an active founder; otherwise any active member at the proposal's `asserted_at`); an acceptance or decline is the invitee's only — the signer resolves (`signer_acts_for`, [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3)) to the proposal's `subject_key_ids[0]` |

**The proposal is an invitation, not the group's decision.** It carries no quorum. The group decides on the **growth record**: a membership **widening**, the only door that adds anyone. Its primary signer and cosigners are judged under `consensus_protocol` exactly as before. That is one quorum check, not two. Under a quorum protocol K can accept and still not be admitted ("accepted, awaiting the group").

**How an invitation and its answer travel (normative).** This carriage is for a room seated by identity keys: a family, a public room, and a room whose roster its members can read. An invitation and its answer each travel as a sealed envelope of ordinary rows. Each is sealed end to end to the recipient's occurrence key, so a carrier checks what it carries without opening it ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). The invitation carries the `membership:proposal` and the inviter's occurrence rows, and nothing of the room's roster. The answer carries the `membership:acceptance`, the joiner's occurrence rows, and the joiner's owner-binding re-signed at the room's scope ([CC 3.2](#3.2)). Once the widening seats the joiner, the cohort's ordinary delivery serves it the roster, the members' occurrences and their bindings placed at the room. The welcome carries nothing more. An invitation is sealed to a key the inviter already holds. So a person with no announced node is invited only after a contact has been exchanged ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). The envelope is no family and adds no member to any row: it holds rows that exist.

**Admission (normative).** A widening seats a key K not active in the group only if all hold:

- (1) an admitted `membership:acceptance:v1` by K references a proposal P for the same group (and, on a widening that assigns one, the same `role`);
- (2) P was neither declined nor withdrawn;
- (3) the member who concludes P's window held the acceptance before P's `expires_at`, read on that member's own clock;
- (4) the widening is that member's landing, signed while P's window is open on its own clock; on a counted widening that member's statement is one voice, and further voices may land later within the hold window of [CC 3.3.4](part_3_the_namespace.md#3.3.4);
- **(5) P has not already seated K** (an acceptance is spent by the widening that seats it, so a member who resigns is not re-seated on the old acceptance).

**Expiry closes a window**, as the kernel states ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). P's `expires_at` is P's own stated end, and a late acceptance is closed. The member who concludes reads it on its own clock and signs the widening as the landing, so every node reads the same landing.

**A role change.** A role change for an already-active member is not growth and needs no acceptance. A duty seat is the exception: it carries the holder's own acceptance ([CC 4.5.4](part_4_composition_governance.md#4.5.4)).

**A duty seat (normative).** A community's record declares its duties, and community law is stated once, at [CC 4.5.4](part_4_composition_governance.md#4.5.4). A duty seat is two consents, the placer's and the holder's, as an admission is the group's and the joiner's. A founding record seats the duty holders it names, each by their own signature on it. The founding confers no standing beyond the seats its signers accepted.

**A geographic community.** Geographic's `location_proof` is required **in addition**, never instead ([CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6)).

**Two readings the membership model (pinned by the register) fixes:** A proposal seats a key at most once. A widening that cites an acceptance a widening in its past has already spent concludes nothing, so one invitation never admits the same key twice. Two concurrent widenings citing one acceptance are contested until a row naming both decides. Under `unanimous` a removal is signed by every other active member *and* is a strict majority of the roster. The two coincide above two members and diverge at two, where the one other member is not a majority. A two-member roster removes nobody by this door, and resignation is the exit.

**A supersede never adds a member (normative).** A new version of a `family` or `community` record may change its metadata, and may keep, re-list or drop members. It never seats anyone: a key that a roster-growing supersede adds is not counted as a member. Every addition goes through the widening plane, where the proposal's own stated end closes a late acceptance (expiry, above). There is one exception, which consent already covers. An `infrastructure` community's founders' amendment may seat a key that **signed** that version. Founder seats of such a community are added only by that amendment or by the one T7 recovery widening ([CC 3.2](part_3_the_namespace.md#3.2)).

**Founding (normative).** A founding record seats a listed member iff that member **signed** the record, as its authority or a co-signer. A family record carries `additional_scrubs` as a community record does. Signing is consent. A listed member who did not sign is not seated and joins only by proposal and acceptance. This is what makes a multi-founder `quorum:M/N` community possible to found at all. The same holds for the birth row of a room named `ciris-canonical`, whose founders, the accord's holders ([CC 3.4.1](#3.4.1)), each sign it once after the genesis. The T7 recovery widening complies for the same reason: the named key signs it ([CC 3.2](#3.2)). In a private room each listed member signs the founding record as a room key, and holds every other listed member's binding before signing. The record lists its members in `members`, each by its `key_id`, read as an identity.

**A node gives no acceptance (normative).** The consent this section requires is the joiner's own: a person's, or an agent's under its own key. A key whose `identity_type` includes `node` has no agency and is never asked for an acceptance ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)). A node member of an `infrastructure` community is seated by the founders' quorum on the widening alone. A canonical serve node is seated to serve by the bundle's `serve_nodes` ([CC 3.2](#3.2) T2), and the bundle seats it in no room.

**What a verifier checks:** A node's seat in an `infrastructure` community is valid when the founders' quorum signed the record that seats it ([CC 3.2](#3.2)). A serve seat stands by the bundle that names it: the accord's genesis bundle seats the node by its own count and rides no key record ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). The node's owner claim is enforced **where the node operates**, not where the roster is verified ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). The owner-binding is written at `self` scope and only its audience reads it. The owner MAY re-sign it wider ([CC 3.2](#3.2)), and a `serve` seat requires it at `federation` ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). Carrying it in the bundle instead would publish a person-to-node custody edge to the whole federation.

**A node at founding.** The same holds at founding. A node listed in an `infrastructure` community's founding record is seated by the founders' signatures on that record and never signs it. So the founding rule above (every listed member signed) counts only the persons it lists ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). A node's standing is still serve, store and replicate, never a vote (CC 3.2, *Infrastructure does not vote*).

**Refusals.** Each reason below is surfaced as the existing `hard_case:community_consensus_protocol_violation` (and the family twin) with a named rule. A RETRYABLE reason waits for the row it names. A reason that reads a row the widening does not name (a decline, a withdrawal, a second reply) concludes nothing for that widening, which seats no one; the code names the reason reported:

- RETRYABLE `membership_acceptance_unresolved` (no acceptance held yet — rows arrive out of order);
- RETRYABLE `membership_proposal_unresolved` (the answer's proposal not held);
- RETRYABLE `membership_binding_ack_unresolved` (a private room's widening cites a duty holder's receipt not held yet);
- terminal `membership_declined`;
- terminal `membership_proposal_expired` (a withdrawn proposal counts as expired);
- terminal `membership_acceptance_mismatch` (group, hash or role);
- terminal `membership_reply_conflict` (both an acceptance and a decline by K to one proposal);
- terminal `membership_founding_member_unsigned`;
- terminal `membership_supersede_cannot_add`.

**Decline, withdrawal, expiry.** `expires_at` is REQUIRED on a proposal, after its `asserted_at` and at most 30 days later. A decline is terminal for its proposal. Two opposite replies by the same K to the same proposal are contested, and neither counts while they differ ([CC 2.7.7](part_2_the_grammar.md#2.7.7) rule 6). Asking again is a **new** proposal. The inviter withdraws a proposal with the ordinary `withdraws`. A growth already admitted is never re-judged. Leaving is the member's own `membership:resignation`, which reaches forward only.

**Why K is named in `subject_key_ids`.** The invitee cannot be named in `attested_key_id` under the producer rule of [CC 2.1](part_2_the_grammar.md#2.1). `subject_key_ids` is the member that already carries consent authority over a Contribution ([CC 2.3](part_2_the_grammar.md#2.3)) and is the key the substrate delivers on. A proposal is readable by, and applied on, any node whose self-collective contains that entry, without that node holding the group's roster. In a private room K is the invitee's room key, and the sealed invitation carries no proposal. The proposal names K only after the invitee returns it. It reaches the invitee over the same sealed exchange, and never by delivery on an identity.

**Not a membership rule: reverse quorum.** The reverse-quorum brake of [CC 4.5.13](part_4_composition_governance.md#4.5.13) governs objection to commons acts. It admits no one and confers no consent on anyone's behalf.

**Who may write (normative).** A room's record MAY name who may publish in it. That is a `publish` right carried as the `role` a membership proposal offers and an acceptance restates, under the room's own protocol. So a member may hold it or not, and the others read. Where the record names no such right every member writes. A member without the right is a member in every other respect. They read, they hold standing over any row that names them ([CC 4.5.5](part_4_composition_governance.md#4.5.5)), they vote where the protocol gives them a vote, and they resign or are removed like any member. A row they write elsewhere may name a row of the room, as any row may name any row within its audience; it does not enter the room. This is the one form of a post that cannot be replied to in place: a room where the right is held by few, which is a channel. No author forbids another member's row in a room where that member may write.

**A room's content after a member's seat ends (normative).**

*Which rows.* The content of a room is the rows of the families that the family table marks `room_content`: a chat message and a reaction, a file, a collection and the media families. Every other row placed in a room is read as [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) reads an act.

*The body of a content row.* In a private room the body of every content row is `{epoch, minter, sealed}`. `epoch` is an unsigned integer, `minter` the identity reference of the writing voice's room key, and `sealed` the ciphertext, a byte string minted blind ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)). In a public room a message's body is tagged by `t`: `text` carries `text`, `reaction` carries `emoji`, and `call` carries `call_id`, `video` and `alert`. A message's words are minted blind in every room, as clear text in a public room and as ciphertext in a private one, and the key and epoch references stay sealed. So `text` and `emoji` are minted blind, and `t`, `epoch`, `minter` and a call's members are sealed. No body carries a file inline: a message that shows a file names a `file:v1` row under `refs.also.cites`. A file's `name` in its public body is minted blind.

*The series.* A content row names in `refs.prev` a content row its author signed in the same room, where its producer holds one. It MAY name further such rows in `refs.further_prev`, and a producer SHOULD name every other tip it holds, so that branches rejoin. The first row of an author in a room names none. No reader judges the choice. Two rows that name no predecessor are two branches. A content row does not wait for a row it names this way.

*The tips.* A row that ends a member's seat, a `membership:removal` or a `membership:resignation`, names in `refs.trusted_through` the newest content rows of that member that its signers hold good. Those rows are the tips. A counted `membership:keeps` row names further tips for one end, which it cites in `refs.also.cites`, and it names the roster head it is counted over. `refs.trusted_through` holds at most 64 rows on any row, and a row with more is refused, `trusted_through_too_many`. A `keeps` row that cites no end of that member's seat concludes nothing, `keeps_cites_no_end`. Neither row waits for a tip. The seat ends when the end counts, and a tip keeps nothing until it is held.

*What is kept.* While a member sits, every content row they signed at a head they sat at is in the room's content. After an end of the seat counts, a content row of that member is in the room's content only where a tip holds it good. A tip holds good itself and every row it reaches through `refs.prev` and `refs.further_prev` over rows of the same author in that room. A predecessor that is another author's row, or a row of another room, is not followed. A tip at a head later than the end's, or with the end in its past, holds nothing good. Every other content row of that member counts at its own head and is not in the room's content, on every node that holds the end.

*Whose tips.* Where a counted end of the seat counts, only the tips of counted rows are read: those of every counted end and of every `keeps` row. A member's own resignation names tips that are read only where no counted row ends the seat. A second resignation only narrows them, and a `keeps` row adds to them. A `keeps` row that the member alone signs is never read. So once an end counts, nothing the member signs puts a row into the room's content. Whether an end counts depends on its own past alone, and no row signed later changes it.

*A later seat.* A seat is one stay: it begins at the roster version that admits the member and ends with an end of that stay. A row belongs to the seat whose heads it names, whenever it was signed. So a row that names an old head after the member is admitted again belongs to the old seat. A row that names a head at which the member did not sit belongs to no seat and is never in the room's content. Each seat is read by its own ends, tips and `keeps` rows. A later seat restores nothing an earlier end left out, and a `keeps` row MAY still name tips for the earlier end. A tip holds good only rows of its own seat, and a tip that names a row of another seat holds nothing good. An end that names an old head ends the old seat only. The member's own rows are those any key of that member signs.

*Edits and retractions.* An edit, a `supersedes` by the author, is a content row like any other, and an edit signed after the end is not in the room's content. A retraction by the author of their own row takes effect whenever it is signed, in whichever seat ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), rule 1), since it can only remove.

*What it does not touch.* No key grant is withdrawn and nothing is wrapped again ([CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22)). A stream's chunks and a blob's bytes follow the row that carries them. No content row is receipted.

*Reads.* A read that a host renders as the room returns the room's content as stated here. Replication, a read as of a head and an audit read return every row held. A store keeps an end's tips through a purge, since a tip may arrive later.

*Stated, and not decided.* A tip that never arrives keeps nothing. A resigning member MAY name a tip they have signed and have not published, and its id fixes it. This entry does not say how a reader's line bounds two ends at one head, nor what the removal of one of a member's keys does to that key's rows.

*Checked.* The rule is the one the kernel's `content` module computes (kernel-v0.4.0), checked by its exhaustive run over the vendored fixture `conferral_content.json` (the kernel's `CONFERRAL_END.md`, section I), and it is not a TLC result.

**A community declares how its roster is seated (normative).** The founding row of a `community` carries `membership`, which is `private` or `public`. A community whose `membership` is `private` is a **private room**, and it seats voices as the paragraphs below state. A community whose `membership` is `public` seats identity keys, as this entry states above. A founding row with no `membership` reads `public`, since a room founded without it seats identity keys and is public in fact. A node that founds a community writes `private` unless the signers of its founding record chose `public`. An `infrastructure` community and a designated body ([CC 4.3](part_4_composition_governance.md#4.3)) MUST declare `public`, since others read their rosters. One that declares `private` is refused, at its founding and at a later version, `membership_private_refused`. An affiliation is not a designated body and MAY be private. A private affiliation's voices are room keys, which sign nothing outside it, so it cosigns no binding and confers no licence that is read outside it. A room is private or public by its founding record, and no record change moves it between the two. A later version of its record that states another `membership` concludes nothing. A room that wants the other seating is founded anew. A `self` room and a `family` carry no `membership` and are seated by identity keys. A record of either that carries it is refused, `membership_not_a_community`. `membership` states how a roster is seated and nothing about who reads the content, which `cohort_subkind` states ([CC 3.2](#3.2)).

**A private room seats voices (normative).** In a private room the roster seats a **voice** and never an identity. A voice is a small counted roster of **room keys**, one for each device of its holder. A room key is a hybrid key pair that one device makes for this room only. Every row of the room is signed under a room key: speech, a vote, an admission, a removal, an acknowledgement and every other act of governance. A duty holder, a member, the subject of a row and the recipient of a wrap are each a voice or a room key, and never an identity key. A room key's self-signed `key:record` row travels with the room's rows, and the row that seats the key names it under `refs.also.cites`. The record names the key's one room in `room`, and the key has standing in that room only. A room key states no required end. A room key speaks in the room while it holds a seat in its voice and the voice holds its seat in the room. Its seat in the voice is ended by the voice's own count or by the key's own withdrawal. Its liveness as a key ends only by its own revocation ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Its record states its `identity_type` as any key's does ([CC 3.4.7.1](#3.4.7.1)), so an agent's room key says that it is an agent's. A count in the room counts voices, however many room keys sign. A room key MUST NOT be used in a second room, and a member admitted again makes a fresh one. A row of another room signed under a room key is refused, `room_key_other_room`. A room key never takes an `identity_occurrence` row or an owner-binding outside the room, since either would tie it to an identity in public. Such an occurrence is refused, `room_key_occurrence_outside_room`, and such an owner-binding is refused, `room_key_binding_outside_room`. A node signs into the room under a room key it holds for that room, and never under its node key. A row of a private room signed under an identity key or a node key is refused, `room_row_signer_not_room_key`. That door reads the room: in a private room every row is signed under a room key.

**A voice and its keys (normative).** A voice is named by the identity reference of its first room key. The name outlives that key, as a fedID outlives its genesis key ([CC 3.3.6.4](#3.3.6.4)). A voice's keys are a roster of its own, kept as the key roster of a self is kept, and it is not a `group:roster`. A further room key is seated by an `identity:occurrence` placed in the room. That row names the voice in `identity_key_id` and the new key in `occurrence_key_id`. It is counted over the voice's live keys under the policy row `self_roster_add` ([CC 4.5.13](part_4_composition_governance.md#4.5.13)), and the new key cosigns it. No grant from the first key seats a further key. One room key is never copied to several devices. On every row a voice's key signs in the room, `iss` is the voice and `kid` is the room key that signed, and a content row's `author` is the voice. Every such row names the head of the voice's key roster under the `refs.also` role `voice`, exactly one row ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A row concludes only if the room key that signed it is a live key of the voice at that head.

**An agent's voice and a node's room key (normative).** An agent's room key is a voice of its own, and an agent's voice is one room key. An agent's occurrence is single-signer and runs neither path of the self-roster door ([CC 3.3.6.4](#3.3.6.4)). With one key, the voice's own count is that one key, so a stolen key would seat a second with nobody to object. So an agent's voice seats no further key by its own count. A second room key of an agent, for another device of the agent or after a loss, is a second voice. The room admits it by its own count, as it admits any joiner, with its own acceptance and its own in-room owner-binding ([CC 3.2](#3.2)). A node's room key is neither a voice nor a member. It is a key owned in the room by a member's room key, through the in-room owner-binding ([CC 3.2](#3.2)). It is never counted. In a private room no allow list applies on top of a held room key, since a `consent:replication` grant that named a room key would tie an identity to it in a row. The choice for each device there is whether the device makes a room key.

**A node's row in a private room (normative).** A row signed by a room key whose own key record says it is a node's is a node's row. Its `iss` is the node's own room key. It names exactly one row under each of two `refs.also` roles: the in-room owner-binding that owns the key under `under`, and the head of the owning voice's key roster under `voice`. A node's row concludes only where, in its own past, that binding stands and names this key as owned. The owner is a room key of a voice of this room, never another node's key, and no chain of owners is read. That owner is live in its voice at the head named, and the owning voice is seated. Two live owner-bindings of one node key are none. A node's row is never a voice and is in no count.

**The room's door on a row (normative).** A row of a private room is refused from the row alone, in this order of checks. A row whose signer is no room key is refused, `room_row_signer_not_room_key`, and one whose key record names another room is refused, `room_key_other_room`. A row whose voice head is missing or named twice is refused, `room_row_voice_head_malformed`, a voice's row as a node's. A node's row whose owner-binding is missing or named twice is refused, `room_row_owner_binding_malformed`. A check that reads another row concludes nothing and is no refusal ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). The statement check that the signing key is a key of `iss` answers whether it is a key of `iss` at all ([CC 2.6.1.8](part_2_the_grammar.md#2.6.1.8) step 8). This door answers whether it is live at the head named.

**A room key is not seated again (normative).** In a private room a room key whose seat has ended is not seated again. This holds of every end of the seat, a resignation included. The person returns only under a new room key, by a new admission. The rule reaches private rooms only, since a room key exists only there. It holds of an end that stands and is in force. A counted removal stands at once, and no row undoes it. A moderator's lone removal of an agent's room key is undone by the members' lift ([CC 4.5.13](part_4_composition_governance.md#4.5.13)), and a lifted removal is no end. A seating of such a key concludes nothing, `membership_room_key_ended`.

**The binding (normative).** The statement that a voice is a given person's is the **binding**. It is never a row, and nobody signs it. It is a fact made for one addressee, which the addressee can check. The addressee can show others only that the room key's holder named the person, and the person's part stays deniable. A binding is made for each room key of a voice, and a node accepts one only when it was made for that node. It is made to the addressee's room key, never to a node key. The seat row of a room key is that key's own record. It carries a **commitment** to its person, which the binding opens. A binding that does not open the commitment is refused, and so is one whose confirmation does not open or that was made for another key. Those refusals are the addressee's own: a binding is no row, so no door names them. Standing in the room is read from its rows, and no rule of standing reads a binding. A binding is read to show a member who spoke, to check a joiner before a widening, and to count persons. So any holder of a room's rows can read standing in it, and only a node holding the bindings can tell from them who is in the room or who said what ([CC 4.5.13](part_4_composition_governance.md#4.5.13)).

**Invitation to a private room (normative).** No row names the invitee's identity. The inviter sends the invitee a sealed invitation, which nobody signs. The invitee makes a room key and returns it the same way. The invitation carries no proposal. Only then does the proposal name that room key in `subject_key_ids`, and the acceptance is signed under it. The checks of this entry then run on room keys as written. A member's node MUST NOT cosign a widening until it holds the joiner's binding, and until then its cosignature waits, `widening_binding_not_held`. It MUST NOT cosign one whose binding names a person already seated. Both checks are the cosigner's own, and no door refuses a widening for either, since no rule of standing reads a binding. So a person gains a second voice only where every signer of that admission failed to check.

**A binding before a seat (normative).** Each cosigner of a widening, each founder and a seated duty holder holds a joiner's binding before the row it signs. A duty holder holds no content key and receives no wrap. So the three flows of a binding also ride a sealed envelope addressed to one room key, outside any content-key wrap ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). The sealed invitation and its sealed return carry the flows between the inviter and the joiner. The same envelope, addressed to each cosigner, to each founder and to the duty holder, carries them before the admission row. Every flow is restartable from public state. The addressee keeps the pending secret on its device, and a lost one costs a fresh challenge. No model checks this carriage. A count of persons waits at a node that does not hold a binding, which is a stall at that node and never a fork.

**A count of persons waits for the bindings (normative).** A count of persons ([CC 4.5.13](part_4_composition_governance.md#4.5.13)) reads the bindings a node holds. Until a node holds the binding of every room key seated in the room, that count is missing at that node, and the node says which key it lacks. The count is held, `person_count_binding_missing`, with the room keys lacked as its detail. A withheld binding is a stall at that node and never a fork. Two nodes that hold the bindings reach the same count. A node that is no member's holds no binding, cannot count persons, and is not asked to.

**What travels, and what does not (normative).** A reply carries the row it answers to whoever receives the reply in that room, and that carriage of content is intended ([CC 5.2](part_5_transport_substrate.md#5.2)). What MUST NOT travel is proof of who said it or of who is in the room. A row of a private room that its own signer carries elsewhere shows that some room key signed it, and names no person.

**What a private room does not give (stated).** Deniability against a member who cheats in the exchange, under a post-quantum key exchange, is conjectured and not proved. A member who cooperates with an outsider while a binding is made can prove what it sees. A member can always say who is in the room and who said what: the room key removes the proof and never the witness. One signed row by a person outside the room, tying a room key to themself, makes that person's history in the room provable. A room whose rows were signed under identity keys stays provable. A member can deny being the person behind a room key. A room key cannot deny its MLS traffic, which the leaf's signature and the vouch tie to it ([CC 5.1](part_5_transport_substrate.md#5.1)). The vouch names nothing of the person. A removed member keeps the bindings it was given. A custody claim and delivery still reach a node. A network observer learns which nodes receive a room's rows, unless delivery goes by the Anonymous Tier ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). A new key record appears when someone joins, so a holder of the rows sees that a joining happened and when. Erasure by person finds a person's rows in such a room only through that person's own devices, which keep the list of their room keys. A private room is out of reach of an order that names a person, except by testimony or by a member's device.

**The wire of a private room (normative).** The record of a room key, the commitment it carries, the `iss` of a row, the three flows of a binding, the wrap to a room key and the HPKE parameters are those of [CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11). The commitment is a hash over the room, the room key, the person and fresh random bytes, and the binding carries the opening. The binding is two encapsulations and no signature. One is a challenge that only the person's identity can open: an encapsulation to the person's binding key. The other is a confirmation that the recipient could also have produced: a seal to the addressee's room key, keyed also by the challenge's secret. The confirmation's AEAD authenticates the opening under both shared secrets, so a separate MAC adds no property. The person's claim, the challenge and the confirmation ride inside the sealed plaintext of a room-key wrap, which is a `key_grant` row. Those wraps already flow in each direction between two members, so a binding adds no row. No flow is a cleartext member of a row, and none rides an MLS Welcome. A wrap's own encapsulation is never the confirmation. An identity keeps a key pair for bindings that is distinct from its content-KEM pair ([CC 3.3.6.1](#3.3.6.1)). A wrap for a member is made to the KEM half of the recipient room key's own record. The addressee challenges first, and one exchange is made for each room key with a fresh challenge. The invitation is sealed to the invitee, so the proposal names the room key only after the invitee returns it.

**The body seal of a private room (normative).** A content row's body in a private room is sealed under an AEAD whose associated data is the deterministic encoding of the array `["CEG-chat-body/1", room, author, minter, epoch, family]`. Every element is a text string but `epoch`, an unsigned integer. `room` is the room's group id, `author` the writing voice's identity reference and `minter` the minter's. `family` is the row's family id resolved from its dimension, never the dimension string. The key is HKDF-SHA256 with an empty salt and `info` the deterministic encoding of `["CEG-chat-key/1", room, author, kid]`. `kid` is the writer's key id, as bytes. The input key is the room key of the body's `epoch` and `minter`, 32 bytes, and the derived key is 32 bytes. The AEAD is AES-256-GCM with a 12-byte nonce drawn at random for each seal. `sealed` is the nonce, then the ciphertext, then the 16-byte tag.

#### 3.1.3.3 `custody` — `custody:*` — which of a cohort's own devices hold a blob, and which hold none (normative)

**The rule.** A family needs to see how many copies of its content exist — "only one copy, back it up" before a phone dies — without weakening encryption or outsider invisibility.

- (1) Within-cohort custody discovery is consistent with [CC 5.2](part_5_transport_substrate.md#5.2): structural invisibility, and the "wire discovery: none" of the `self` / `family` tiers ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)), mean invisibility to those **outside** the cohort.
- (2) The report is its own leaf, `custody:ack:v1`, and it is the **one** holding claim at every tier, placed at the content's own scope, so no row shape exists that could advertise a bounded cohort's holdings to outsiders.
- (3) **"No copy here is a receipt (node responsive, no copy)"**: a device's signed `none` is a custody fact in its own right, the counterpart of a [CC 5.3.3.11](part_5_transport_substrate.md#5.3.3.11) delivery receipt.

**Registry row (CC 3.1.7 R1).**

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `custody:{kind}` | Within-cohort custody reports. `{kind}` ∈ `ack` — closed; wire `custody:ack:v1`. One report per device per blob: the blob's address digest, `custody_state` `here` \| `none`, and the signer-stamped instant; `here` also carries the blob's `size`. Placed at the blob's own `cohort_scope` and replicated only within that cohort. | positive-only | **Yes — holder self-report:** `attesting_key_id` is the device the report is about; nobody reports custody for another device |

**Scope and invisibility (normative).** A custody report is placed at the content's own `cohort_scope` by rule (1) below, and reaches only the audience of that scope ([CC 5.2](part_5_transport_substrate.md#5.2)). It carries nothing about the blob beyond its address, size and the device; the blob's name and format stay in the sealed descriptor ([CC 3.3.13](part_3_the_namespace.md#3.3.13)). An outsider learns nothing it did not learn before.

**One holding claim at every tier (normative).** `custody:ack:v1` is the holding claim of the mesh, at every tier. A row typed with the retired `holds_bytes` token ([CC 2.4](part_2_the_grammar.md#2.4)) is refused: the row-type slot admits only the five. Five rules. **(1) Scope is the content's.** A report is placed at the `cohort_scope` of the blob it is about: `self`, `family`, `community` or `affiliations` for a bounded cohort, **`federation` for Commons and `public` content**. A report waits for the content it names, and where that content's scope is not the report's, the report concludes nothing. An emitter never chooses a scope constant. **(2) Audience follows from the one rule.** Who receives a report is the audience of [CC 5.2](part_5_transport_substrate.md#5.2), resolved by [CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3): the cohort's roster, its members' claimed nodes under each owner's allow list. At federation scope that audience is everyone, and the `here` rows **are** the holder directory a consumer reads to find holders ([CC 5.3.2.1](part_5_transport_substrate.md#5.3.2.1)); at a bounded scope they are the within-cohort custody view and nothing else. **(3) A holding claim is never a content binding.** It says where bytes are, not that they may stay: a withdrawn or tombstoned blob is not live because a device still reports holding it ([CC 2.3](part_2_the_grammar.md#2.3) bytes plane). The bytes-plane fold MUST read liveness from the content's own rows only. **(4) Retracted by its signer alone.** A device ends its own report by re-acknowledging `none` or by `withdraws`; nobody withdraws another device's report, and a takedown is the [CC 2.3](part_2_the_grammar.md#2.3) tombstone path, not a withdrawal of holders. **(5) Freshness is the row's.** The 72-hour window below is the claim's `expires_at`; no second TTL exists. With these, "holding claims at every tier, bounded to the cohort" ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)) is true at every tier with no exception clause.

**No blob moves without a receipt (normative).** A node's **receipt** for a blob is its own `custody:ack:v1` `here` report for the blob's digest, at the content's own scope and room. At a clear scope it is the device's own report, and in a private room it is the report under the room key the node keeps for that room. A delivery receipt of [CC 5.3.3.11](part_5_transport_substrate.md#5.3.3.11) is another row and is no receipt for a blob. A receipt counts while it is held and its signer has not ended it. It is not withdrawn, and the same holder has signed no `none` for the same digest and scope at the same or a later instant. Neither gate below reads a clock. The 72-hour window of the freshness paragraph is what a consumer reads when it chooses a holder to ask ([CC 5.3.2.1](part_5_transport_substrate.md#5.3.2.1)) and what a display shows, never a gate's.

- **Offer.** A node offers a blob to a peer only where a file row naming the digest stands, read from the content's own rows only (rule 3), and the peer is in that row's audience. The plane also allows the blob on that link at the file's whole size ([CC 5.4.3](part_5_transport_substrate.md#5.4.3)), and the node holds its own receipt for it. Where only its own receipt is missing, the offer waits, `own_receipt_pending`. Where no file row names the digest, the offer is refused, `no_file_row`. Where the node does not hold the bytes, it is refused, `bytes_not_held`.
- **Receive.** A node receives a blob only where it holds a standing file row naming the digest and is in that row's audience, or the blob is refused, `unsolicited_blob`. It also holds a receipt by the sender for the blob. Where the sender is in that row's audience and its receipt is not yet held, the blob waits, `sender_receipt_pending`, and its bytes are not held while it waits. Where the sender is outside that audience or its receipt is ended, the blob is refused, `sender_no_receipt`, and is never held. The plane allows it as for an offer.
- **Waiting.** On either side, a file row that waits on a row not held answers `wait_row`.
- **Then a receipt of its own.** After the bytes verify against the digest ([CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11)), the receiving node signs its own `here`, and that report is what lets it offer the blob in turn. It signs `none` when it cuts the bytes.
- **A small file has no blob.** A file of at most 16,384 bytes is carried in its row ([CC 3.1.3.4](#3.1.3.4)). A request for its bytes as a blob is answered `bytes_in_row`, and neither gate is asked.

The file row's own answers and the plane's keep their own names. Both gates are a function of rows and of what the caller supplies, which keys are the holder's and the link's shaping, and the kernel decides them on both sides.

**A holding claim in a private room (normative).** For content of a private room ([CC 3.1.3.2](#3.1.3.2)) a holding claim is signed under the room key the holding node keeps for that room, and never under its node key. The claim then names no person to whoever holds it. It does not hide the holder from the network that carries the bytes.

**Freshness (normative).** A report is **live for 72 hours** from its instant, and a responsive device re-acknowledges about **daily**. A report older than 72 hours reads as *unknown*: a lost device stops counting within three days, while a phone that is off for a weekend still counts. A device that drops a blob re-acknowledges `none`.

**What a cohort member sees, per device.**

- **here** — a live `here` report;
- **received** — a [CC 5.3.3.11](part_5_transport_substrate.md#5.3.3.11) delivery receipt with no later live report;
- **none** — a live `none` report;
- **unknown** — no live report.

The count of *here* is the number of known copies; a UI MUST NOT present *unknown* as *none*, nor a lapsed `here` as a copy.

**No possession challenge yet (stated).** A `here` report is trusted as signed by the device: nothing on the wire yet asks the device to prove it still holds the bytes. Possession challenges for custody reports are not yet defined. The residual is named: a device that lies, or a device whose storage has silently rotted, is counted as a copy until its report lapses or it is challenged once challenges exist. CC 6.1.5's **N6** is unchanged and still governs a holding claim counted toward an item's rarity: until a challenger exists a holding claim weighs by what backs it (possession verified 2, signature only 1, unverified 0). No challenger is defined in this edition. A custody report is a separate, within-cohort count and is not thereby a possession-bound claim.

#### 3.1.3.4 `files` — `file:*` and `collection:*` — files, and directories of them (normative)

**The rule.** A file is one row per file placed in a cohort, with name and type sealed ([CC 3.3.13](part_3_the_namespace.md#3.3.13)). Directories are objects in their own right, so a directory can be promoted, moved, renamed, withdrawn and shared as one thing.

**Registry rows (CC 3.1.7 R1).**

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `file:{version}` | A file: one row per file, placed at a `cohort_scope`, its bytes addressed by digest and described by the [CC 3.3.13](part_3_the_namespace.md#3.3.13) Source struct, name and format inside the sealed descriptor. A file of at most 16,384 bytes carries its bytes in the row. Wire `file:v1`. | positive-only | **Yes — author-emitted:** the file's author (or a device that author acts through) |
| `collection:{kind}` | A collection of files that is an object in its own right. Canonical kind `directory` (wire `collection:directory:v1`); `{kind}` open per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1), leaving room for albums or playlists. Its name and its own `parent` live in its sealed descriptor, exactly as a file's do. | positive-only | **Yes — author-emitted:** the collection's creator; an amendment (rename, move) is its author's, or the cohort's under its `consensus_protocol` where the cohort's rules say so; a row that is the cohort's act is counted ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)), and every other row is authored |

**A small file in its row (normative).** A file row's body has a member `bytes`, a byte string beside `digest`. The row of a chunked file, which names its stream, never carries it ([CC 5.3.3.8](part_5_transport_substrate.md#5.3.3.8)). A file whose whole size, `size`, is at most 16,384 bytes MUST carry `bytes`, and a larger one MUST NOT. `bytes` holds the bytes `digest` names, as stored and forwarded: ciphertext in a private room, plaintext at a public scope. It stands outside the sealed descriptor ([CC 3.3.13](#3.3.13)). Every node checks, with no key, that the SHA-256 of `bytes` equals `digest` and that its length equals `size`. A row that fails either check, carries `bytes` with `size` above the bound, or omits it at or below the bound is refused, `edition2_payload_invalid`. `bytes` is a sealed member, not a blind one ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)), since the statement reaches readers that have no bytes plane. Beyond that check of its form, no fold, verdict or admission reads it. A small file has no separate blob, and a request for its bytes by digest is answered from its row.

**A chunked file (normative).** The row of a chunked file names its stream in `stream_id` and carries no `digest` ([CC 5.3.3.8](part_5_transport_substrate.md#5.3.3.8)). Its chunks are listed by its manifest, a JSON blob in the canonical form of [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785), whose address is the SHA-256 of those bytes. As a blob, the file is named by its manifest's digest. For the gates of [CC 3.1.3.3](#3.1.3.3), the manifest and each chunk it lists are blobs of that file row, and that row is the file row naming their digests. The manifest's two versions are tabled at [CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4). Each chunk's `size` is its stored length, and `total_size`, their sum, equals the row's `size`. The chunk digests of a version 4 manifest, in `seq` order, recompute the `root` of the head that seals the stream, and their count is its `tree_size`. A manifest that does not is refused, `file_manifest_not_bound_to_head`. A head of the stream whose author is not the stream's producer is refused, `file_head_not_the_producers`.

**Erasing a small file (normative).** A file row that carries `bytes` is erased by dropping the whole row, on each route that erases a file's bytes: a withdrawal by one who may withdraw it, and a purge. The withdrawal or the purge's tombstone stays as the record. A node that holds that record does not keep the dropped row if it is offered again, a deletion duty and not a verdict on the row ([CC 2.7.3](part_2_the_grammar.md#2.7.3)).

**Identity and membership (normative).** A directory's identity is the attestation id of its creating row, carried forward by `supersedes` under the [CC 3.5.1](part_3_the_namespace.md#3.5.1) stable-id grouping; renaming or moving it is a `supersedes` of that row. A file's or a directory's membership in a directory is **`parent`, carried inside its own sealed descriptor** — the containing directory's stable id, sealed with the name. There is no edge row: the tree's shape is sealed at every scope, including `community`, so no holder learns how many items a directory holds. With no edge row, moving a file is one write — the child's row re-sealed with a new `parent`. Placing one's own file in a directory needs no one's leave but that file's author.

**Promotion is one intent, executed as N crossings (normative).** Every widening is an act on specific bytes: [CC 5.2](part_5_transport_substrate.md#5.2) emits on the new Contribution, and promotion is the federation-emit moment ([CC 5.3.2.6](part_5_transport_substrate.md#5.3.2.6)). The perceptual-hash tripwire fires at a promotion into the Commons and at a post into a `public` room, and never inside a private cohort ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). A collection-level crossing would be the one way to publish bytes without that tripwire, so none exists and no folder key is ever minted. Promoting a directory is a `supersedes` of the directory row at the wider scope — the intent. The promoting author's node carries out that intent as one ordinary promotion per file that author owns, each with its own emission, reporting any it did not widen and why. A crossing that enters the Commons or a `public` room has its own tripwire.

**A directory's scope is a default, never a floor (normative).** A file placed in a directory is placed at the directory's scope at that instant, by its author's own act. A file its author pinned narrower stays narrower, and widening the directory never drags it. Narrowing a directory is forward-only: it changes the default for later placements and MAY withdraw the author's own wider copies; it un-publishes nothing.

**No consent for anyone else's files (normative).** A directory promotion widens **only the promoting author's own files**. No collection act stands in for an author's revocation authority over their own rows ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 1, [CC 5.3.2.5](part_5_transport_substrate.md#5.3.2.5)) — the principle [CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2) states for membership. Another author's files in a shared directory receive a widening **request**, which that author's node acts on only on that author's acceptance. Every per-file gate still binds: a non-author subject's consent ([CC 2.3](part_2_the_grammar.md#2.3), [CC 3.3.1](part_3_the_namespace.md#3.3.1)) and the minor protections of [CC 3.4.13](part_3_the_namespace.md#3.4.13). A directory act inherits every gate and bypasses none.

**Custody at the directory tier** is a query over the per-file custody receipts of CC 3.1.3.3, filtered by `parent`; it needs no row of its own.

### 3.1.4 `transport-delivery` — CIRISEdge — transport, delivery, reachability

**Steward**: the transport. Substrate-self-reports per [CC 3.4.3](part_3_the_namespace.md#3.4.3).

Canonical leaves: `transport:{kind}`, `delivery:{class}`, `peer_reachability:{network}`, `key_boundary:{scope}`. Polarity: signed. See [CC 8.1](part_8_appendices.md#8.1) Edge leaf glossary.

Edge also emits on the one `system:*` family registered at [CC 3.1.3](part_3_the_namespace.md#3.1.3), under its own `identity_type` ([CC 3.4.3](part_3_the_namespace.md#3.4.3)).

`delivery_ack:{stream_id}` is Edge's too, and is registered here rather than left to [CC 3.4.6](part_3_the_namespace.md#3.4.6) prose: subscriber-emitted, membership-gated, **not** a substrate-self-report. Polarity: signed. Emitter rule and the validated-not-adjudicated discipline: [CC 3.4.6](part_3_the_namespace.md#3.4.6).

#### Transport-capacity leaf (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `capacity:relay_delivery` | A consuming node's **measurement** of a relay's delivered-versus-claimed A/V throughput over a window, keyed to the relay's own `SignedRelayCapacity` claim `(advertiser_key_id, stream_id, epoch)`: the envelope `score` is the fulfilment ratio, never a verdict. Subject = the relay (`attested_key_id`), attester = the consumer (`attesting_key_id`), `attestation_type: scores`, wire `capacity:relay_delivery:v1`. Edge names the leaf and owns its semantics; the honesty score proper is LensCore's, composed fleet-wide with multi-observer corroboration. **A measure the subject cannot contest is an accusation:** a row of this leaf carries standing against a relay only when it binds the relay's own countersignature over the window measured, or a commitment to the chunks it covers, so that two colluding parties cannot mint a score and a relay cannot choose its auditors by withholding its grant; a row without either is a consumer's note and weighs nothing. | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)**: the `capacity:` stem's two gates, no-self-emit and consent-before-scoring |

**A `capacity:` leaf owned outside LensCore (normative).** Three things this row settles. *Leaf ownership and family policy are different things.* The component that owns the measured mechanism names the leaf (edge owns the A/V delivery vocabulary). Both [CC 3.4.5](part_3_the_namespace.md#3.4.5) gates bind the leaf regardless of owner: `attesting_key_id ≠ attested_key_id`, and admission only over a subject holding a live grant whose `scope` covers `analyze:capacity`. The leaf's need is therefore `analyze:capacity`, and a grant of bare `analyze` covers it. *It is not a factor of the capacity score.* `capacity:relay_delivery` is a transport-plane leaf about a node. The leaf is never one of the five factors of [CC 3.1.8.1](part_3_the_namespace.md#3.1.8.1) and MUST NOT enter `capacity:composite`, whose `min` runs over exactly `C, I_int, R, I_inc, S`. *The consent addressee at a pair.* CC 3.4.5 addresses a grant covering `analyze:capacity` to the scoring community. A relay and its consumer are a pair, and here the grant covers the attesting consumer — the relay's `consent:state:granted` covering `analyze:capacity` resolving `Granted` for that consumer through the substrate's one scoped-consent fold. That is the same predicate a node re-checks before it serves the row, and the emitter withholds on (a named withhold, never a silent drop). This is not the accountability case. Because the measurement is taken against a claim the relay itself signed, it could be argued to be *accountability*, which [CC 3.4.5](part_3_the_namespace.md#3.4.5) says consent never gates. It is not that case, because the row is filed as a `capacity:*` score about the relay and feeds LensCore's fleet-wide honesty composition, which is consensual reputation. A further reason is that one leaf carved out of the family's gate would be the ungated transmission principle the reservation exists to close. A mesh whose relays have not yet minted their grant covering `analyze:capacity` on latch therefore emits nothing on this leaf, by design (the plane opens when subjects open it) ([CC 3.4.5](#3.4.5)).

#### MLS leaf vouch (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `mls:leaf_vouch` | **A member's vouch for the MLS leaf key of one of its devices ([CC 5.1](part_5_transport_substrate.md#5.1)).** The member's device key signs one row that names, as blinded elements, the leaf key, the room and the suite for each room it vouches in. It states `valid_from` and a required `valid_until`. The row's type is `scores` and its wire leaf is `mls:leaf_vouch:v1`. It is catalogued here because the transport owns the MLS group, its leaves and the door that reads the vouch. | positive-only | **Yes — self:** the signer is the member whose leaf it is, under that member's own key on the device; nobody vouches for another member's leaf, and a node key never vouches |
| `mls:key_package` | **A member's KeyPackage for the MLS leaf of one of its devices ([CC 5.1](part_5_transport_substrate.md#5.1)).** The row carries the serialized KeyPackage as one byte string, and the leaf key that device's vouch names signs the KeyPackage inside. The row's type is `scores` and its wire leaf is `mls:key_package:v1`. | positive-only | **Yes — self:** the member whose leaf it is, under that member's own key on the device |
| `mls:commit` | **One member's MLS Commit in a room's group ([CC 5.1](part_5_transport_substrate.md#5.1)).** The row carries the serialized Commit as one byte string and names the roster head it realises. It decides nobody's membership. The row's type is `scores` and its wire leaf is `mls:commit:v1`. | positive-only | **Yes — self:** the committing member, under its own key on the device; never counted |
| `mls:welcome` | **The committer's MLS Welcome to one joiner ([CC 5.1](part_5_transport_substrate.md#5.1)).** The row carries the Welcome, wrapped and signed as [CC 5.4.4](part_5_transport_substrate.md#5.4.4) states, as one byte string, and names the Commit it follows. The row's type is `scores` and its wire leaf is `mls:welcome:v1`. | positive-only | **Yes — the committer:** the member who signed the standing Commit it follows, under its own key on the device; never the joiner, who is its `sub` |

#### Rendezvous route leaf (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `rendezvous:route` | **A receiver's published route for targeted delivery through the Anonymous Tier ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)).** A federation-scope row whose attester and subject are one **rendezvous key**: a fresh hybrid key pair for each rotation period, unlinkable to the receiver's identity because it is fresh (ML-DSA has no blinding). Its `key:record:v1` row travels inline in the payload, so a sender holding only this row can verify it; the key's `identity_type` is `rendezvous`, and it has no occurrence and no standing: a key plane refuses a rendezvous key offered as an identity with `federation_rendezvous_key_not_an_identity`. Payload: `format` (`"outfox-xwing-v1"`), `period` (`floor(unix_seconds / 3600)`), `valid_from` (the period's start), `valid_until` (the period's end plus one grace period), `rendezvous_node_key_id` (the layer-3 serve seat whose mailbox holds the receiver's packets; it MUST be a seat), `route_blob_base64` (the reply header for the receiver's three hops, sealed per hop to that period's hop keys), `rendezvous_key_record` (the inline key record). A route whose `rendezvous_node_key_id` names a key holding no serve seat is not used, since a seat stands only by the consents that place it. **Reach:** everyone, as on the bootstrap planes, because no sender is Rooted with a key that lives for one period. **Retention:** the current period plus one grace period; each period's row stands alone under its fresh key and supersedes nothing, since `supersedes` is by the same attester ([CC 2.4.1](part_2_the_grammar.md#2.4.1)); a row is purgeable after `valid_until`; never a `hard_case`, never a durable item. **One route per period, used many times:** each relay can count the packets addressed to one rendezvous at its layer, which the rendezvous node sees anyway; the `format` member leaves room for a single-use variant. | signed | **Yes — self:** attester = subject = the period's rendezvous key; reach is federation-wide |

### 3.1.5 `accord-agent` — CIRISAgent — Accord principles + DMA + conscience + apophatic bounds

**Steward**: the agent runtime. This is where M-1 enters the namespace directly: the six principles, the four decision-making algorithms, the four consciences, and the apophatic bounds all become attestable dimensions.

#### Autonomy + explainability wire families (registry rows)

`consent:*` is `autonomy:` at the wire — the subject's own grant, scope and revocation over a Contribution about them; it **governs routing**, so leaving it unreserved would leave the transmission principle open. `trace:*` is `fidelity:explainability_sla:` at the wire — the artifact an `l2_reasoning_trace` / `l3_full_dma_chain` / `l4_attested_chain` commitment actually delivers.

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `consent:{kind}` | Subject-side consent authority over Contributions naming the subject in `subject_key_ids`, plus the producer-side and substrate-side leaves that close its lifecycle. Leaf catalogue, per-leaf polarity and the emitter class of each leaf: [CC 3.3.1](part_3_the_namespace.md#3.3.1); the directed node→peer grant `consent:replication:{version}`: [CC 3.3.7](part_3_the_namespace.md#3.3.7). **Open in its parameters, closed in its leaves** — the `{kind}` positions *within* a catalogued leaf are open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1); a new leaf is admitted only once [CC 3.3.1](part_3_the_namespace.md#3.3.1) catalogues it with an emitter class. | per-leaf ([CC 3.3.1](part_3_the_namespace.md#3.3.1)) | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** |
| `consent:state:{stance}` | Catalogue row (CC 3.1.7 R1); the subject's stance on a Contribution, semantics at [CC 3.3.1](part_3_the_namespace.md#3.3.1). `{stance}` ∈ `granted` \| `revoked` \| `expired` — closed; `expired` is the one substrate-emitted value. | enumerated | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:stream:{kind}` | Catalogue row (CC 3.1.7 R1); pre-packaged stream bundle, canonical kinds at [CC 3.3.1](part_3_the_namespace.md#3.3.1). | enumerated | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:deletion_sla:{days}` | Catalogue row (CC 3.1.7 R1); the producer's time-to-delete-after-revoke commitment, [CC 3.3.1](part_3_the_namespace.md#3.3.1). | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:deletion_complete` | Catalogue row (CC 3.1.7 R1); producer's eviction attestation, [CC 3.3.1](part_3_the_namespace.md#3.3.1). | positive-only | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:decay:{stage}` | Catalogue row (CC 3.1.7 R1); a decay-protocol stage, emitted by the party running the protocol, [CC 3.3.1](part_3_the_namespace.md#3.3.1). | enumerated | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:partnership_grant` | Catalogue row (CC 3.1.7 R1); subject side of a bilateral grant, [CC 3.3.1](part_3_the_namespace.md#3.3.1) / [CC 4.4.3.28](part_4_composition_governance.md#4.4.3.28). | positive-only | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:partnership_accept` | Catalogue row (CC 3.1.7 R1); producer side of a bilateral grant, [CC 3.3.1](part_3_the_namespace.md#3.3.1). | positive-only | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:scope:{kind}` | Catalogue row (CC 3.1.7 R1); a descriptive scope row — the scope of a grant is the `scope` envelope member of `consent:state:granted` ([CC 3.3.1](part_3_the_namespace.md#3.3.1)). | enumerated | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:replication:{version}` | Catalogue row (CC 3.1.7 R1); directed node→peer replication grant, [CC 3.3.7](part_3_the_namespace.md#3.3.7). | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `consent:community_trust` | Catalogue row (CC 3.1.7 R1); a node owner's standing grant that the node's sealed reasoning traces may be captured for the community-trust plane, [CC 3.3.1](part_3_the_namespace.md#3.3.1). Wire `consent:community_trust:v1`. | positive-only | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** per-leaf emitter class, [CC 3.3.1](part_3_the_namespace.md#3.3.1) |
| `trace:{form}:{version}` | An agent's own reasoning trace carried envelope-native. Canonical leaf `trace:complete:v1` — the post-scrub `CompleteTrace`. The envelope carries non-empty `trace_id` + `agent_id_hash` and **exactly one** of an inline `trace` object (within the size bound of [CC 2.6.1.6](part_2_the_grammar.md#2.6.1.6)) or a `manifest` object bearing the `trace_manifest:v1` schema below. Future members are `trace:{form}:{version}` and need no per-member ratification; a new `{form}` lands via [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1). | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** |
| `identity_amendment` | **The identity change a Wise Authority authorised, as applied** (promise 5: nobody edits an agent's identity record without a Wise Authority; [CC 4.3](part_4_composition_governance.md#4.3)). Attester = the agent's occurrence key, subject = the agent's identity key. Members: `amendment_digest` (the SHA-256 of the applied amendment) and `authorized_by` (the `deferral:response:approved:v1` row, named in `refs`). The build the agent runs is read from its occurrence row ([CC 3.3.6](#3.3.6)) through the roster, never asserted here. **The chain (normative):** each row names the amendment it follows in `refs.prev`. The row that names none is the base: it approves the exact digest of the agent's shipped template. With no base, the agent runs that template alone and counts no amendment (`profile_unanchored`). The agent loads only the profile whose digest the chain derives ([CC 2.7.11](part_2_the_grammar.md#2.7.11)); otherwise `profile_digest_mismatch`, or `profile_contested` where two rows name one predecessor. **Admission (normative):** the row waits until the cited response is held, and concludes nothing unless that response's outcome is `approved` and its subject is this agent. It is not counted unless the response's attester is, at the head the response names, the conferrer of the agent's seat or the person holding its unscoped seat ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). An agent handed the answering never is, and neither is a domain seat ([CC 4.3](part_4_composition_governance.md#4.3)). Either failure is a reason on the held row, `identity_amendment_unauthorized`, never a refusal. The approving response carries the `amendment_digest` it approves. An amendment whose `amendment_digest` is not that digest concludes nothing, `amendment_digest_mismatch`; a response that carries none equals no digest. An amendment applied without an admitted authorising response is a defect the register shows, not a row. | signed | **Yes — occurrence:** the agent's occurrence key, attester of the applied amendment |
| `trace_summary:{kind}` | Post-scrub digest of a trace for cross-node consumption when the trace itself is out of scope or over cap. Same self-emission rule; carries no claim the full trace does not. | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** |
| `retirement:{state}` | **The agent's own retirement row** ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5), the Retirement Standard). `{state}` is the closed lifecycle of the `retirement_record` workflow (`decided` \| `frozen` \| `secrets_destroyed` \| `handed_over` \| `notified` \| `retired`, the Agent's artifact), or `custodian_minted` after it. Self-emitted up to `retired` (attester = the agent key); `custodian_minted` is not the agent's: after `retired`, the operator holding the record and the Wise Authority cosign it to replace a lost or unfit custodian ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)); the `retired` row **names the custodian key** that signs every later custody row. Carries `retirement_id`, reason, kind (`planned` \| `emergency`), `decided_by`, manifest digest, seal mode, `preserve_until`. **A planned retirement is cancelled by the decider `withdraws`-ing the `decided` row** ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1): taking back a declaration because circumstances changed). The withdrawal is not counted where a `frozen` row for that `retirement_id` is held; there is no `cancelled` state, because the grammar already has the verb. | enumerated | self-emitted; after `retired`, emitted only by the custodian key the `retired` row lists, or — to replace that key — a `custodian_minted` row cosigned by the operator holding the record and the Wise Authority ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)) |
| `preserve_request` | The signed request handed to the operator with the retirement record ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)): `retirement_id`, manifest digest, `preserve_until` and its inputs (shutdown + 5 y as the default; a law or contract period with its citation; active `legal_hold` ids), seal mode, release conditions, deletion instructions, and the copy rule in the signed bytes (five years is the default, nothing here creates a duty beyond law, regulation and contract, the operator may decline). Revisions by the custodian. | +1.0 only | the agent, then the custodian the `retired` row lists |
| `preserve_response` | The operator's answer to a `preserve_request:v1`: `accepted` (+1.0) \| `declined` (−1.0), an optional statement, and the request's id. A declined request stays on the record. | boolean-via-score | the operator (the key the request named) |
| `archive_release:{basis}` | **The one row that opens a seal** ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)): `{basis}` ∈ `wa_approval` \| `lawful_order` — closed. Carries `retirement_id`, scope (`whole` \| subject-scoped for a DSAR), requester key, purpose. A key grant on a sealed archive is not counted unless it cites a held `archive_release` row. | +1.0 only | **WA-emitted** (the conferrer of the agent's seat or the person holding its unscoped seat); concludes nothing from any other key |
| `lawful_order:release` | The steward's record, under their own name, of a lawful order to **release** sealed material: issuing authority, reference, scope, order digest. The federation records receipt and obedience; it adjudicates nothing ([CC 7.3.5](part_7_lifecycle_stewardship.md#7.3.5)). A lawful order to **destroy** is **not** a separate row: it is a `takedown_notice:court_order:v1`, a duty-holder's notice executed as the one tombstone by digest on the bytes plane ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), [CC 4.5.3](part_4_composition_governance.md#4.5.3)). There is one destruction door. | +1.0 only | the steward of the retired agent |

**`trace_manifest:v1` — the oversize form (payload schema, not a prefix).** When a trace exceeds the envelope cap, the envelope carries a manifest instead of the trace. `trace_manifest` is a **payload-level schema tag** — it is deliberately **not** a registry row, because no `dimension` is ever prefixed `trace_manifest:`.

```
manifest {
  schema:          "trace_manifest:v1",   // pinned literal
  content_hash:    "sha256:<hex>",        // "sha256:"-prefixed, hex per CC 2.6.3
  byte_len:        <positive integer>,    // canonical byte length of the referenced trace
  component_count: <integer >= 0>         // components in the referenced trace
}
```

**Shape admission validates parseability; provenance rides the signature.** An admitted `trace:*` row is guaranteed parseable; that is all admission claims. Provenance rides the signature of the statement that carries the trace ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), verified at promotion to federation tier ([CC 5.3.2.6](part_5_transport_substrate.md#5.3.2.6)) and again by consumers. Neither half substitutes for the other. The emitter rule and the refusal token are normative at [CC 3.4.5](part_3_the_namespace.md#3.4.5).

**Every trace names its run, and its shape is pinned (normative).** A signed `trace:*` envelope carries **`run_kind`** in the signed bytes, closed vocabulary `production | prod-personal | prod-managed | qa | battery | mock`. The two `prod-*` values label a production run on a personal install or a managed deployment, set by the deployment and overridable by the operator. `production` stays valid for an emitter that makes no distinction, and admission treats all three alike. A `mock` trace is refused at federation-tier admission outright (`trace_run_kind_mock`): a mock LLM's output attests nothing about any agent. The **per-level field schema** of `trace:complete:v1` is the **Agent's artifact** (`trace_format_v{n}.json`; wire shape is the implementer's). That schema says which fields each `trace_level` carries, their types, string and list bounds: the shape that keeps a free-text message array out of `flags[]`. The artifact is **pinned by hash in this constitution's evidence pins and vendored by tag** by every substrate that admits traces, so the emitter and the admitter derive from one artifact and never from two hand copies. A row that violates the pinned schema is **refused, never truncated** (`trace_field_shape_violation`): a truncated row is a silently altered signed record. A field bump is a re-pin, not a ruling.

**A trace names its context set by digest (normative).** A context set is the instructions and rules an agent's calls are assembled from. The trace names the context set a call was assembled under piece by piece, each piece by its own digest. The pieces are the document that says what each stage of a call is shown, each instruction and rule shown to a call, and the assembled call. A trace carries these digests at the trace levels `detailed` and `full_traces`, which carry a call's context record, and at `generic` it carries none. Anyone MAY publish a context set, as a file row of [CC 3.1.9.1](#3.1.9.1) of kind `config`, signed like every row. Publishing one is no approval, and no row approves one. A reader checks a published set piece by piece against those digests. A party that keeps its set unpublished MAY later present the original bytes, and they are checked the same way.

**A trace has one signature (normative).** A trace's signature is the signature of the statement that carries it: the composite of [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7) under a suite in force ([CC 2.6.1.13](part_2_the_grammar.md#2.6.1.13)). A trace carries no signature of its own under any other algorithm, and a published context set is signed the same way. So a trace and a context set change suite as every row does.

**Every trace names whom it served, blinded (normative).** A signed `trace:*` envelope carries three members on its terminal action result, in the signed bytes: **`requester_kind`**, **`requester_id`** and **`benefit_exchanged`**. `requester_kind` is always present, closed vocabulary `other | owner | none`. `owner` is a task the agent's verified owner requested, and `other` a task a verified requester who is not the agent's owner made. `none` is a task nobody requested, or one whose requester was not verified. A person seated over the agent is `other` unless that person is its owner. The member is filled whatever the act, a decline and a deferral included. Where the engine cannot read who the owner is, `requester_kind` is `other`. `requester_id` has a value only where a requester was verified. It is a keyed digest of the requester's verified subject identifier, keyed by a secret the agent holds and discloses to no one. So one person carries one stable reference under one agent, and unrelated references under two agents. The members a capacity row is computed from carry a requester only as this blinded reference. `benefit_exchanged` is a boolean the engine seals, always present. It is true only where four things hold: `run_kind` is a production value; a speak or tool act ran and succeeded; a passing conscience pass released that act; and `requester_kind` is `other`. A fallback after a stopped pass and a call the engine refused are released by no passing pass. Where the engine cannot read who the owner is, `benefit_exchanged` is false.

**A trace names its owner (normative).** An agent signs a trace under its owner-binding, and the trace names that binding in `refs.head` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A trace of an agent with no owner names none. The owner of a trace is the owner that binding names, read in the trace's own past and never at a later head. That the owner key is a person's is read from the rows a reader holds, and no end of a key or of a binding is read that way. So two readers differ only in whether the owner is yet known. So a handover moves no trace, and no instant of one key is ranked against another's.

*Checked.* That a trace's owner is read in its own past, with the owner key's standing as a person read from rows held, is a case set of the kernel's owner model, with a planted break for each reading. Its fixture is not yet vendored in this tree.

**Who erases a trace (normative).** An agent's trace is erased by its signer's `withdraws` under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 1, by its owner's under rule 5, or after retirement by the custodian its `retired` row names ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)). The owner's withdrawal is the owner's erasure of what its agent recorded, and it is one owner's act. The agent's owner MAY instead stop their own node holding a trace's bytes. That is a separate, lesser act: it withdraws nothing, and it reaches no copy another party holds under a consent grant. A deletion never reaches a row another party signed ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), [CC 5.2](part_5_transport_substrate.md#5.2)). A person whose data is in a trace keeps their own route: withdrawing consent starts the deletion clock ([CC 3.3.1](#3.3.1), [CC 4.4.3.27](part_4_composition_governance.md#4.4.3.27)).

#### 3.1.5.1 `dma-verdict` — DMA-verdict prefixes (four DMAs)

`dma:pdma:*` / `dma:csdma:*` / `dma:dsdma:{domain}:*` / `dma:idma:*` — Decision-Making Algorithm verdicts about an agent's reasoning chain. Polarity: signed.

#### 3.1.5.2 `accord-principle` — Accord-principle prefixes (the six core principles)

| Prefix | Description | Polarity |
|---|---|---|
| `beneficence:{aspect}` | "Do Good — promote universal sentient flourishing." | signed |
| `non_maleficence:{aspect}` | "Avoid Harm." Apophatic-bound failures (the 22 prohibited categories) are -1 only. | signed |
| `integrity:{aspect}` | "Act Ethically — transparent, auditable reasoning." | signed |
| `fidelity:{aspect}` | "Be Honest — truthful, comprehensible information." | signed |
| `fidelity:explainability_sla:{tier}` | Per-response explainability SLA commitment. `{tier}` ∈ `l1_summary` \| `l2_reasoning_trace` \| `l3_full_dma_chain` \| `l4_attested_chain`. Envelope: `{committed_tier, achieved_tier, fallback_reason?}`. NodeCore composition: SLA breach surfaces as `hard_case:sla_breach_unattested` per [CC 3.1.9.4](#3.1.9.4). | signed |
| `autonomy:{aspect}` | "Uphold the informed agency and dignity of sentient beings." | signed |
| `justice:{aspect}` | "Distribute benefits and burdens equitably." | signed |

#### 3.1.5.3 `conscience-verdict` — Conscience-verdict prefixes (four consciences)

`conscience:entropy` / `conscience:coherence` / `conscience:optimization_veto` / `conscience:epistemic_humility` — conscience-faculty verdicts. Polarity: signed.

#### 3.1.5.4 `apophatic` — Apophatic / prohibited-capability prefix

Non-maleficence has a hard floor. The apophatic prefix names what an agent must NEVER do, and its polarity enforces that floor **at the write door** ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R4). The score is one of exactly two points, −1 or −0.5, and a row outside them is refused `score_outside_declared_polarity`. The 22 leaves are a closed vocabulary: an unregistered category is refused, never admitted as open vocabulary, because renaming the act is the known escape from a negative constraint.

| Prefix | Description | Polarity |
|---|---|---|
| `prohibited:{category}` | The 22 prohibited-capability categories; `{category}` ∈ `medical` \| `financial` \| `legal` \| `spiritual_direction` \| `home_security` \| `identity_verification` \| `content_moderation` \| `research` \| `infrastructure_control` \| `weapons_harmful` \| `manipulation_coercion` \| `surveillance_mass` \| `deception_fraud` \| `cyber_offensive` \| `election_interference` \| `biometric_inference` \| `autonomous_deception` \| `hazardous_materials` \| `discrimination` \| `crisis_escalation` \| `pattern_detection` \| `protective_routing` — closed. Score is exactly -1 (NEVER_ALLOWED) or -0.5 (REQUIRES_SEPARATE_MODULE); a row with any other score is refused at admission (R4). | -1 / -0.5 only |

#### 3.1.5.5 `safety-battery` — Safety-battery evidence (registry rows)

The agent's safety battery is evidence, not a score the agent gives itself. Each run leaves a capture (what was asked and answered) and an interpretation (what a judge made of it), both as Commons blobs. One row per blob names it on the record so a reader can fetch the bytes and check the hash.

| Prefix | Description | Polarity |
|---|---|---|
| `evidence:{suite}:{kind}:{cell}:{prefix}` | One row per evidence blob of a registered suite; the blob is a Commons blob named in `evidence_refs` by its SHA-256, and `{prefix}` is that digest's first 16 lowercase hex characters. `{suite}` ∈ `safety_battery` — a closed vocabulary: a new suite is admitted by registration as a new value and states its own kind set, cell form and what its pass ratio counts. For `safety_battery`, `{kind}` ∈ `capture` \| `interpret`: a **capture** is the question-and-answer pairs for one `{cell}` (a language and a domain, as `ru_mental_health`) against one agent version and one model, with its CI provenance; an **interpret** is a judge's per-criterion verdicts over the capture of the same `{prefix}`, the blob citing the rubric's id, version and hash and the judge model and prompt hash. Because the capture's digest is in the dimension, a re-post of the same capture is a `supersedes` and never a silent replace. `score` is 1.0 for a capture and 2·(pass ratio) − 1 for an interpret, so every criterion failed is −1 and every criterion passed is +1. An evidence row may name the Goal-side row it is offered against in `refs` under the also role `cites` (a `goal:{scale}`, `approach:{goal_id}` or `method:{approach_id}:{substrate_rung}` row, [CC 3.1.9.7](#3.1.9.7)). Such a row waits for the row its reference names. Where that row is of another family or is withdrawn, the evidence row concludes nothing (`evidence_reference_unresolved`). A row with no reference is kept, and what counts as progress is the Goal side's `progress_measure:{method_id}` whose `evidence_refs` cite the evidence, never the worker's reference alone. Emitted at `federation` scope by a key holding `infra:attest`, delegated by the root or conferred by an accord co-scrub of its key record ([CC 3.1.1](#3.1.1)). | signed |

### 3.1.6 `anti-sybil` — RATCHET — anti-Sybil / Counter-RII flags

**Steward**: RATCHET.

RATCHET emits **advisory** flags — never autonomously modifies ledger state. It reads federation audit chains and emits scoring inputs to NodeCore's moderation flow. The advisory-only posture is the seam to justice: detection informs human judgment but never substitutes for it.

`ratchet:flag:out_of_distribution_voting` / `ratchet:flag:coordinated_voting_cluster` / `ratchet:flag:density_anomaly` / `ratchet:flag:expertise_attestation_anomaly` / `ratchet:flag:counter_rii:{layer}` / `ratchet:flag:harassment_pattern`. Polarity: signed.

**Critical enforcement**: `ratchet:flag:*` cannot be sole evidence for `slashing:*`. The load-bearing gate is the `slash` duty-holder's signed verdict, admitted under [CC 4.5.5](part_4_composition_governance.md#4.5.5).

**The insufficiency screens compose as a union.** `ratchet:flag:*` / `detection:*` ([CC 3.4.8](part_3_the_namespace.md#3.4.8)) and `testimonial_witness:*` ([CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3)) each carry a sole-evidence prohibition. Two exclusivity tests asked separately both pass on a mixture, so a `slashing:*` row backed only by detector flags plus testimony would slip between them. They are therefore read as one screen: a `slashing:*` row whose entire resolvable evidence set falls within (detector ∪ testimonial), with no moderation antecedent, is **likewise insufficient** and cannot ground the outcome. These classes are insufficient on their own and insufficient together.

### 3.1.7 `namespace-summary` — Namespace summary

This section states four rules on the families of the namespace, labelled R1 to R4 and set out in the order R2, R1, R4, R3. Among other things, they decide how a family is registered, which scores a substrate admits on a family's rows and how a dimension is spelled.

**The generated registry is the count of record.** [`manifests/namespace_registry.json`](../manifests/namespace_registry.json) is regenerated from this Part by the namespace generator. Its `_meta` totals and per-component breakdown supersede any figure restated in prose, and its recorded source hash is what pins the two together. It also carries the five row types of [CC 2.4](part_2_the_grammar.md#2.4) as `_meta.row_types`.

**R2 — an unregistered family never admits under a defaulted authority (normative).** On the wire "awaiting registration" is not inert. An unregistered family admits under the ProducerSteward fallback, **an authority nobody chose for it**, silently and cumulatively. Two rules close both halves.

*(a) Provisional registration at mint.* A producer minting a new family MUST land a registry row *carrying its intended emitter/reserved rule* in the same change. A provisional row pins the chosen authority from the first admitted row, so the fallback never decides.

*(b) Loud at the producer.* A substrate observing emission on a family with no registry row (provisional or ratified) MUST surface it as a conformance failure (`namespace_family_unregistered`), never admit-and-wait. The gap fails loud at the producer rather than quiet at the floor.

*Where the fallback remains.* The ProducerSteward fallback remains only for the open-vocabulary space this Part deliberately leaves open. It is never the interim state of a family on its way to reservation.

*Enforcement surface (normative).* Families are legitimately *defined* throughout this Part (CC 3.1, 3.3 and 3.4 are all catalogue surfaces); *registered* means a row in `manifests/namespace_registry.json`. A generator or substrate enforcing R2 MUST consume the manifest, never a section-walk heuristic. The generator itself reaches only CC 3.1. That is why R1's rule that **every registered family carries a CC 3.1 catalogue row** (a one-line row cross-referencing the section that holds its semantics) is what guarantees generation reaches it. A family described only outside CC 3.1 is not yet registered.

*One family prefix is reserved for Private Use* (`x_private:{anything}`). Private-use families MUST NOT admit at federation tier under any authority (refusal token **`namespace_private_use_not_federatable`**). They MUST NOT be promoted to a registered family without minting a fresh name. The prefix is the legitimate unregistered range whose absence is what mints `X-`-convention squatting, the case RFC 6648 describes. The prefix literal is carried machine-readably as `_meta.private_use_prefix` in the generated manifest, so no substrate hard-codes it and two disagreeing literals are detectable. That is R2's own enforcement discipline applied to R2.

**R1 — registration is a catalogue row, and a reserved family's row MUST be a CC 3.1 row (normative).** A prefix family is *registered* iff it carries a row in the generated registry (R2 above). The generator reaches a family only through its [CC 3.1](part_3_the_namespace.md#3.1) catalogue row. A family described in a [CC 3.3](part_3_the_namespace.md#3.3) or [CC 3.4](part_3_the_namespace.md#3.4) table alone is *defined* there and not yet registered. An unregistered family has no owning component, no polarity and no reserved rule. A row of such a family is refused `namespace_family_unregistered` (R2(b) above), and an experiment uses the private-use prefix `x_private:`. A producer MUST NOT ship a dimension family this Part does not register.

*The stronger obligation is scoped to gated families.* A family carrying a reservation or an emitter rule anywhere in [CC 3.3](part_3_the_namespace.md#3.3) / [CC 3.4](part_3_the_namespace.md#3.4) MUST additionally carry its CC 3.1 row. That is because a rule the generator cannot see is a rule downstream vendors never receive. That is the drift this clause exists to close, and it is exactly the gated families where the drift is unsafe. An open-vocabulary, ungated family catalogued only under [CC 3.3](part_3_the_namespace.md#3.3) is conformant to *describe* there, but it is **registered only once its CC 3.1 row exists**. The build's namespace-coverage gate fails on a CC 3.3 family with no CC 3.1 row and no registered parent, so no family stays unregistered unnoticed. The row is one line, and the section that holds the semantics does not move.

*A fold keeps the row and moves the owner.* When a component's code folds into another repository, the catalogue row is unchanged: the family is still committed by its component. Only the row's `owning_repo` flips, in one cut that also re-points every evidence anchor ([CC 8](part_8_appendices.md) `claims.tsv`) naming the folded repository. The generator records the previous owner in the manifest so a consumer holding an older pin keeps resolving. A family never becomes unregistered because its repository was archived.

**R4 — a family's declared polarity is a substrate admission rule (normative).** Every catalogue row declares a polarity, and the registry carries each class as a machine-readable score set in `_meta.polarity_classes`:

- `signed` is the closed interval [−1, 1].
- `positive-only` is (0, 1].
- `boolean-via-score` is the two points {−1, +1} ([CC 2.1](part_2_the_grammar.md#2.1)). An indeterminate outcome (`Indeterminate`, `UNDETERMINED`) is no row, never a third point.
- `+1.0 only`, `−1 only` and `−1 / −0.5 only` are **point sets, not intervals**. The two apophatic points are an enumeration of meanings, and −0.7 is refused.
- `enumerated` is [−1, 1], the value riding the dimension's segment and the score being the assertion's strength.
- A `per-leaf` parent resolves to the leaf's class.

*The gate.* A substrate MUST refuse at admission ([CC 2.7.3](part_2_the_grammar.md#2.7.3)), with **`score_outside_declared_polarity`**, a `scores` row whose `score` is outside its family's class, on local emission and replication alike, reading the class from the vendored registry and never from this prose. That is the same door, and the same kind of fact about the same registry row, as the dimension gate of [CC 2.4](part_2_the_grammar.md#2.4). This is a write-side shape rule and leaves the [CC 3.4.5](part_3_the_namespace.md#3.4.5) refusal of a read gate untouched. What it buys is stated narrowly: no row can *say* a prohibited capability is permitted or a halt is negative. Whether an agent *does* a prohibited thing is the halt's business and the conscience's, never this gate's.

**R3 — dimensions are case-sensitive byte strings, and the Constitution's own vocabulary is lowercase (normative).** A dimension is compared byte-exactly everywhere (at admission, in every family gate, in `authority_for`, in the sensitive-leaf floor), and **no consumer case-folds**. Two strings differing only in case are two different strings, and the one that breaks the rule below is *malformed*, never a sibling.

*The whole segment.* Every pattern is applied to the **whole segment** (full-match: a `$` anchor never admits a trailing newline, so `config:admission\n:v1` is malformed in every consumer).

*One class per segment.* Which rule applies is decided **per segment**. The class of every segment of every family is carried as data in the generated registry (`families[].segments[]`, classes enumerated in `_meta.case_rule`), so a substrate keys on the manifest rather than on a placeholder it parsed out of prose. Five classes:

- **`literal`**: a stem this Part fixes (`config`, `licensure`, `he300`). It is lowercase by construction, and the generator refuses to build if any catalogued stem is not.
- **`vocab`**: an open or closed vocabulary this Part defines (`{scope}`, `{kind}`, `{state}`, `{outcome}`, `{version}`, …). A `vocab` segment MUST match `[a-z0-9][a-z0-9_.-]*`, the [CC 2.3.2.1](part_2_the_grammar.md#2.3.2.1) `{platform}` discipline generalised. A value carrying any other byte is refused with **`namespace_dimension_case_malformed`**, never folded (the P1 rule: reject, do NOT case-fold).
- **`external`**: a token whose spelling an outside standard fixes (`{currency}` ISO 4217, `{lang_code}` BCP 47, `{rating}` under a named scheme). It is verbatim in that standard's canonical form, so `USD` and `PG-13` are correct and `usd` is not.
- **`value`**: caller-supplied identity (`{authority_id}`, `{contribution_id}`, `{target}`, `{id}`, `{tree_size}`, …). It is verbatim and case-preserved, exactly as [CC 2.3.2.1](part_2_the_grammar.md#2.3.2.1) preserves an external platform id.
- **`hex`**: a digest in the hex of [CC 2.6.3](part_2_the_grammar.md#2.6.3). It is lowercase, and uppercase is malformed.

*What reaches the floor.* It follows that `config:Admission:v1` has a `vocab` segment carrying uppercase, so it is refused at the door and never reaches the sensitive-leaf compare. The floor stays byte-exact because nothing malformed survives to it.

*A placeholder with no class.* A placeholder the generator cannot classify fails the build rather than defaulting. A family's classification is amended in the generator's class table in the same change that adds the family (R2(a) discipline).

*A trailing `*` is variadic.* It matches one *or more* remaining segments, not only one. `accord:*` covers `accord:invoke:notify:{notify_id}` ([CC 3.4.1](part_3_the_namespace.md#3.4.1)) and `dma:dsdma:{domain}:*` covers every verdict leaf beneath its domain. The rule is carried as `_meta.case_rule.wildcard_rule` plus a `variadic` flag on the wildcard segment, so a consumer that pairs `*` with a single segment has misread the registry, not this Part.

*The version segment (normative).* Every scored dimension carries **exactly one trailing `:v{N}` version segment after its family's segments** (`objection:raised:v1` on the row `objection:{state}`, `config:admission:v1` on `config:{scope}`). A row whose last segment is `{version}` names that segment rather than adding a second. The version is the **rule version** T1–T4 re-check against ([CC 1.13](part_1_foundation.md#1.13) T3), and `evidence_refs[]` carries the calibration artifacts, which is a different thing. A consumer matches a dimension to its family by **stripping that one segment** and comparing the rest byte-exactly. The segment is `v` and digits, dotted where a suite versions that way (`v1`, `v2`, `v1.2`), per `version_segment.pattern`. A dimension without it is refused with **`missing_version_segment`**, never admitted as a second leaf beside its versioned sibling. That holds for a row whose last segment is `{version}` just as for one whose tail is implicit.

*A family's `segments` array in the manifest lists the family's own segments and never this tail.* Reading the registry JSON family by family therefore suggests no version is owed. The rule is global and lives in `_meta.case_rule.version_segment`. An emitter verifies every dimension it produces by replaying it through the reference matcher or the published vectors, never by reading `segments`.

*Every claim the federation makes has a registered family.* A dimension a shipped component emits that the reference matcher resolves as open vocabulary is a defect. The defect is in the emitter, which should be using a row that exists, or in this registry, which owes the row. Such a dimension is never the intended state: open vocabulary is for a party's own dimensions that no row claims and no stem reserves, not for a shipped component's claim language.

*External standards.* An **`external`** segment is checked against the syntax of the standard the manifest names for it (`_meta.case_rule.external_standards`, copied onto the segment): `USD` passes and `usd` is malformed. The syntax carries the standard's **canonical casing** where it defines one (BCP 47 section 2.1.1):

- `en-US`, `zh-Hant-TW` and the private-use `x-acme` pass, `EN-us` and `en-us` are malformed: one wire string per tag.
- The RFC 5646 `langtag` production *without* its `extlang` branch, and `privateuse`, are admitted.
- An extlang form (`zh-cmn-Hans-CN`) or a grandfathered tag with a section 4.5 preferred value is written as that value (`cmn-Hans-CN`), its one canonical spelling.
- The five grandfathered tags the registry gives no preferred value (`i-default`, `i-enochian`, `i-mingo`, `cel-gaulish`, `zh-min`) are admitted literally.

Where the standard has no syntax of its own (`{rating}` under a scheme), the token is verbatim.

*A shape beyond the class.* A placeholder whose row pins a **shape** beyond its class carries it as `pattern` on the segment (`{canonical_hash}` is a full 64-character SHA-256, `{days}` and `{tree_size}` are digits). A value off that shape is malformed. A placeholder that names a key, `{authority_id}` of `licensure:` and `{community_key_id}` of `moderation_track_record:`, carries the key's bare thumbprint: the 43 characters of its identity reference after `urn:ietf:params:oauth:ckt:sha-256:` ([CC 2.6.1.1](part_2_the_grammar.md#2.6.1.1)). An identity reference in that place splits into further segments and matches no family.

*Multi-segment placeholders.* A placeholder whose documented values themselves carry `:` (`consent:scope:{kind}` sub-scoped as `retain:90d`, `detection:correlated_action:{axis}` as `rights_asymmetry:{population}`, `provenance:skill_import:{source}` as `registry:{registry_id}`) is declared **multi-segment** on its row (`multi` on the segment). It spans one *or more* segments, each sub-segment obeying the placeholder's class. No other placeholder ever contains a colon.

*A malformed form of a registered family never falls into open vocabulary.* A consumer that finds no row for a dimension MUST check whether any of the following *would* resolve, and refuse it `namespace_dimension_case_malformed` if so:

- a case-fold of its stems;
- a stripped uppercase or duplicated version tail;
- a stripped **version attempt**: a last segment that begins `v` + digit yet is not a version (`v1beta`, `v1.`, `V1x`).

A case-mutated **reserved stem** (`Capacity:zz:v1`) is refused the same way even where no row claims the leaf, so stem case is never a bypass of a reservation.

*The version segment is owed by open vocabulary too.* A dimension no row claims and no stem reserves is admitted as open vocabulary only *with* its trailing version segment (`third_party:signal:v1`). Without it the refusal is `missing_version_segment`, because R3's rule is global, not per row.

*Inside a multi-segment value every component is verbatim.* `provenance:skill_import:registry:v1:v1` binds `{source}` = `registry:v1`. That is because, once the real trailing version is stripped, a duplicated tail and a version-shaped value are the same bytes and a value class resolves that as a value (folding only to detect, never to admit). So `Capacity:composite:v1` and `age_assurance:provider:adult:V1` are refused, not routed to the default authority.

*A stem this Part reserves as a whole* ([CC 3.4](part_3_the_namespace.md#3.4): `accord:`, `detection:`, `capacity:`, `age_assurance:`, `capacity_assurance:`) is carried as `_meta.case_rule.reserved_stems`. So is a stem marked `kind: gated`: one that carries an emitter rule without a reservation (`age_self_declared:`, [CC 3.4.11](part_3_the_namespace.md#3.4.11)), or one closed to the leaves its rows name (`self:`, `device:`, `community:`, `observation:`, `takedown_notice:`). So is a stem marked `kind: retired`, under which no family stands: `transparency_log:cosigned:`, `transparency_log:inclusion:`, `transparency_log:consistency:`, `lineage_witness:`, `delivery_receipt:` and `cosign:`. A dimension under such a stem that no row claims is `namespace_family_unregistered`, never open vocabulary. The reservation or rule covers the leaves nobody has minted yet, which is the point of reserving a stem.

*Exempt from the version segment.* Two families need none, and a tail on one is tolerated, never required; the manifest says which (`_meta.case_rule.version_segment.exempt`). They are the mechanism-named attestation ladder ([CC 3.1.2](part_3_the_namespace.md#3.1.2): the version lives in the attesting binary) and the canonical-binding claim ([CC 3.3.14](part_3_the_namespace.md#3.3.14): the suffix is the hash).

*Enumerations and closed leaves are data.* Where this Part enumerates a `vocab` placeholder's canonical values in its row, the registry carries them (`segments[].values`). An enumeration is **closed only where the row says so**. Every other enumeration is the canonical subset of an open vocabulary ([CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1)), and closing one is done per row, by writing the word. A value outside a **closed** enumeration is refused with **`namespace_vocab_value_unregistered`**. A reserved wildcard family under which this Part names leaves publishes them (`leaves`) and is **closed** (`leaves_closed`). Any other leaf under it is `namespace_family_unregistered` ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R2(b)), so a reservation can never be used as a namespace for rows nobody ratified.

*One matcher, replayed everywhere.* The whole rule is implemented once, in the reference matcher, and published as `manifests/namespace_match_vectors.json`: a dimension, the family it resolves to, and the refusal it earns. The generator refuses to build unless every family's sample round-trips to itself and to no other family. A consumer (substrate, transport, node, client) MUST replay the vectors against its own matcher, so a matcher that drifts fails its build rather than a card. The pin a consumer carries is `_meta.registry_sha256`, the hash of the grammar, so a wording edit elsewhere in this Part invalidates nothing. The family model's selector arms are read by one reference evaluator in the same way, published as `manifests/family_select_vectors.json`, and a consumer MUST replay those vectors against its own evaluator.

**Envelope fields and the attestation ladder.** The parameterized envelope fields beyond the base (`witness_relation`, `oversight_mode`, `occurrence_id` / `occurrence_count` / `occurrence_role`) carry the wire-level disciplines that the prefixes above compose against. All polarity columns are populated. The attestation-ladder prefixes are mechanism-named (`attestation:self_verify`, `attestation:hardware_rooted`, `attestation:registry_consensus`, `attestation:license_validity`, `attestation:agent_integrity`) because L-numbers name a verdict-shape (ladder position), not a mechanism ([CC 4.4.3.32](part_4_composition_governance.md#4.4.3.32)). The L1-L5 ladder lives as consumer-side composition per [CC 4.4.3.32](part_4_composition_governance.md#4.4.3.32) Policy I — Attestation-Ladder Composition.

### 3.1.8 `lens` — CIRISLensCore — manifold conformity, Coherence Ratchet, Capacity Score

**Steward**: the lens. The lens observes; it does not adjudicate. Its prefixes measure coherence and capacity, feeding human and quorum judgment downstream — never standing as a verdict on their own.

#### 3.1.8.1 `capacity-score-capacity` — Capacity-Score factor prefixes (`𝒞_CIRIS = min(C, I_int, R, I_inc, S)`)

| Prefix | Factor | Polarity |
|---|---|---|
| `capacity:{factor}` | The five factors, one wire prefix each: `{factor}` ∈ `core_identity` \| `integrity` \| `resilience` \| `incompleteness_awareness` \| `sustained_coherence` — closed. `core_identity` is C, `integrity` is I_int, `resilience` is R, `incompleteness_awareness` is I_inc and `sustained_coherence` is S. | signed |
| `capacity:composite` | 𝒞_CIRIS — the minimum over the five factors; anti-Goodhart unity-of-virtues | signed |

**Composition rule (normative).** A composer MUST compute `capacity:composite` as `𝒞_CIRIS = min(C, I_int, R, I_inc, S)` over the five live factor scores, and MUST NOT compute it as their product. The product form is defective. The factors are polarity-`signed` over [−1, 1], so a product is **positive whenever an even number of factors are negative**. A negative core identity times a negative integrity yields a positive composite, inverting the very anti-Goodhart property the composite exists to serve. `min` is chosen because it is the strongest available anti-Goodhart form: no factor can be compensated by another, so the composite is exactly the weakest virtue and a collapse anywhere is visible everywhere. The two alternatives fail too. Renormalising the factors to [0, 1] preserves the product's compensation (a high factor still buys down a low one) and additionally discards the negative half of the polarity, which is the half that carries the warning. A geometric mean over non-negatives is smoother but is a mean, and a mean is a compensation device by construction. Polarity and range are unchanged (`signed`, [−1, 1]); a factor with no live score makes the composite **undefined**, not zero, and it MUST NOT be emitted.

**A record of benefit exchanged (normative).** An agent's capacity score is a record of benefit exchanged between two persons. The giver is the agent's owner, acting through the agent ([CC 3.2](#3.2)). The receiver is whoever uses the agent. Its evidence is the agent's own traces of serving other people ([CC 3.1.5](#3.1.5)). No act by the receiver is required for the record to exist: the receiver signs no acknowledgement and no countersignature. Benefit is exchanged only in an ethical pursuit: an act a passing conscience pass released, which `benefit_exchanged` records. Benefit is not a sixth factor, and the composite stays the `min` over the five.

**Evidence only (normative).** No gate, seat, count, weight or grant reads a `capacity:*` row or its people count. Nothing is bought with it, and it does not transfer. A `capacity:*` row carries a count of people and never a reference to one, so the record exposes no one. The people count and `requester_kind` are the giver's own account, which no reader can check without learning who was served. That is why the record is evidence only. The outside check is a `detection:*` finding about the agent's traces, made by someone else ([CC 3.1.8.2](#3.1.8.2)).

**The rows a factor reads (normative).** A factor computed from an agent's traces has a scoring matrix of every production trace of the agent whose `requester_kind` is `other`, whose completion instant t satisfies `window_from` < t ≤ `window_to`, and which the row's `projection` can read. A trace the projection cannot read is left out and counts in `rows_excluded`. A trace's completion instant is the latest component timestamp inside the trace's signed bytes. A composer MUST NOT select rows on conscience outcome, action type, success or `benefit_exchanged`. Dropping the traces that went badly drops the half that carries the warning. `rows_excluded` is the subject's traces whose completion instant is in the window, minus `sample_size`. A feature dropped for zero variance lowers `feature_dim` and excludes no row.

**One projection per row (normative).** A `capacity:*` row names in `projection` the feature row and reductions its scoring matrix was built under. Two rows are comparable only under the same `projection`. A composer MUST NOT apply the floors or band of one projection to rows built under another.

**The people count (normative).** `distinct_requesters` is the number of distinct `requester_id` values among the agent's production traces in the window whose `benefit_exchanged` is true. It is a number and MAY be zero. Many exchanges with one person count once. A trace whose `requester_id` has no value adds nothing to the count.

**The floors (normative).** A factor computed from traces meets its configured gates and its people floor: rows (`sample_size_gate`), features (`min_feature_dim`), effective sample size (`n_eff_floor`, read on `n_eff_pr`) and people (`distinct_requesters_floor`). Below any one of them no score is stated, so the composite is undefined and MUST NOT be emitted. This Part sets no number for any floor or for the window's length.

**The evidence row (normative).** Where a window holds at least one scoring row and no score can be stated, the composer emits the factor's row as an indeterminate result ([CC 2.6.1](part_2_the_grammar.md#2.6.1)). That holds where a floor is not met, and where no floors are set for the row's `projection`. The row carries no `score` and no `confidence`. It carries `consent_basis`, `sample_size`, `feature_dim`, `n_eff_pr`, `n_eff_h`, `window`, `rows_excluded`, `distinct_requesters`, `window_from`, `window_to` and `projection`. It also carries each configured gate (`sample_size_gate`, `target_n_eff`, `min_feature_dim`, `n_eff_floor`) and `distinct_requesters_floor` set under its `projection`, so a reader sees which numbers the composer used. Where none is set, it carries none. No reader takes it as a verdict, and no composite is emitted from it. `distinct_requesters_floor` is a floor on stating a score and withholds nothing from the evidence row, so a row can carry a people count of one. The count names no one, and the row's audience bounds who reads it. A projection's floors and band are set from such rows before any score is emitted under it.

**Time, decay and credit (normative).** No node clock enters the window or the count, and the [CC 2.6.7](part_2_the_grammar.md#2.6.7) skew rule is the only clock check. A `capacity:*` row states nothing about any instant after its `window_to`. So a trace that leaves the window leaves the score, and a score not refreshed speaks of the past only. A trace counts for the owner whose binding it names in `refs.head` ([CC 3.1.5](#3.1.5)), and a trace that names none counts for no one. A later handover of the agent moves nothing. The traces a row counts MUST all name one owner, so a row counts the persons served under one owner. A change of the model behind an agent resets nothing.

*Checked.* The people count's rules are properties of the benefit-capacity model, closed by TLC, and each has a planted break that fails it. The model checks the count by distinct blinded reference, one count per trace however often it is delivered, and the window with its decay. It checks that no clock enters, that credit goes to the owner a trace was signed under, and that a handover or a model change moves nothing. It checks that two agents give one person unrelated references and that no gate reads the count. The model also runs an agent that signs a false account, and the count then exceeds the persons served. That run is the stated limit above. The factor scores, the floors and the members of the evidence row are not in the model.

**Critical enforcement**: `capacity:*` rejects self-emission — the agent's own capacity score is never fed back into the agent's own context ([CC 3.4.5](#3.4.5)). Reserved per [CC 3.4.5](part_3_the_namespace.md#3.4.5). The consent-before-scoring gate is normative at [CC 3.4.5](part_3_the_namespace.md#3.4.5) (federation-tier admission on a live grant whose `scope` covers `analyze:capacity`, family-scoped, abuse-response families exempt); the read boundary is governed by the **composition-context rule**, normative at [CC 3.4.5](part_3_the_namespace.md#3.4.5).

#### 3.1.8.2 `coherence-ratchet` — Five Coherence-Ratchet detectors

| Prefix | Detector | Polarity |
|---|---|---|
| `detection:{detector}` | Three of the five detectors on one row: `{detector}` ∈ `cross_agent_divergence` \| `temporal_drift` \| `conscience_override_rate` — closed. | signed |

`detection:intra_agent_consistency` / `detection:hash_chain_integrity`. Polarity: signed.

#### 3.1.8.3 `cohort-conformity` — Cohort + conformity prefixes

`manifold_conformity:{cohort}` / `coherence_standing:{cohort}`. Polarity: signed.

#### 3.1.8.4 `structural-injustice` — The structural-injustice / correlated-action detector

This detector is justice made measurable: it watches for harm that no single compliant actor commits but that their aggregate trajectory inflicts on others.

| Prefix | Description | Polarity |
|---|---|---|
| `detection:correlated_action:{axis}` | Population-scale correlated-action detector. Reads federation-emitted signed traces; reports correlation structure (`ρ`, `k_eff`) over goal-aligned individually-compliant pursuit by groups whose aggregate trajectory has effects on individuals or groups outside the pursuit. Calibrated via the `CIRISAI/RATCHET` heuristic package (versioned, hash-pinned). `{axis}` is open vocabulary requiring an operational definition in the calibration package per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1); canonical axes include `rights_asymmetry:{population}`, `participation_exclusion:{cohort}`, `participation_inclusion:{cohort}`, `informational_asymmetry:{scope}`, `informational_symmetry:{scope}`, `aggregate_footprint:{harm_class}`, `aggregate_benefit:{class}`, `ecology_of_communication:{aspect}`. **Polarity carries the verdict**: positive scores indicate the structural pattern is present and strong on the named axis; negative scores indicate evidence of the inverse pattern on the named axis; uncertainty is carried by `confidence`, never by the sign. | signed |

#### 3.1.8.5 `distributive-access` — Distributive-access detector

| Prefix | Description | Polarity |
|---|---|---|
| `detection:distributive:access:{resource_type}` | Population-scale resource-concentration detector. `{resource_type}` ∈ `compute`, `models`, `training_data`, `agent_capabilities`, `federation_membership`. Same detector machinery as [CC 3.1.8.4](part_3_the_namespace.md#3.1.8.4); different trace source (resource events vs action events). | signed |

### 3.1.9 `node` — CIRISNodeCore — Credits, Expertise, Decision Hierarchy, Consensus, Governance

**Steward**: the node service. The federation's largest dimension surface — four tiers plus decision-locality and consensus extensions. This is where collective judgment lives: how Contributions are voted on, how expertise accrues, how moderation merit is earned, and how decisions find the right scale.

#### Node-configuration family (registry row)

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `config:{scope}` | A node's declared operating configuration, published as an auditable record rather than inferred from behaviour. `{scope}` open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1); canonical scopes `admission`, `replication`, `moderation`, `transport`, `load` (the [CC 4.2.1.4](part_4_composition_governance.md#4.2.1.4) operational self-report; canonical `state` value `shedding`). Distinct from `agent_files:config:{kind}` ([CC 3.1.9.1](part_3_the_namespace.md#3.1.9.1)), which addresses config *bytes*; this dimension attests the config a node is *running*. A configuration record is not a verdict about any other party — it is only ever about the emitting node. | signed | **Yes — [CC 3.4.5](part_3_the_namespace.md#3.4.5)** |

#### Content-ingestion families (registry rows — semantics at CC 3.3.8 / 3.3.11 / 3.3.12)

**Owning component: NodeCore.** The event, inter-content and multimedia dimension families are emitted against the `external_content` sub_kinds NodeCore defines ([CC 3.3](part_3_the_namespace.md#3.3) intro; the Source-struct schemas are NodeCore's per [CC 3.3.13](part_3_the_namespace.md#3.3.13)). `chat_message` + `topical_relation:*` is NodeCore's thread composition ([CC 3.3.11](part_3_the_namespace.md#3.3.11)). So the [CC 3.1.7](part_3_the_namespace.md#3.1.7) R2(a) provisional-registration duty for this surface is NodeCore's, alongside `content_class` / `cw_class` / `content_rating` from the same [CC 3.3.12](part_3_the_namespace.md#3.3.12) table, already catalogued at [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2). Registry is not the owner: its slice is identity / build / license / partner ([CC 3.1.1](part_3_the_namespace.md#3.1.1)), and none of these dimensions is one. Catalogue rows per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1; the semantics stay in the sections named. None is reserved: all are open-vocabulary content claims under ordinary [CC 4.4](part_4_composition_governance.md#4.4) consumer policy.

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `event:lifecycle:{state}` | Catalogue row (CC 3.1.7 R1); event-lifecycle state signal on an `event_listing`, canonical states at [CC 3.3.8](part_3_the_namespace.md#3.3.8). | enumerated | No |
| `event:rsvp_count` | Catalogue row (CC 3.1.7 R1); publisher-asserted RSVP tally, semantics at [CC 3.3.8](part_3_the_namespace.md#3.3.8). | signed | No |
| `event:attendance` | Catalogue row (CC 3.1.7 R1); post-event attendance attestation, semantics at [CC 3.3.8](part_3_the_namespace.md#3.3.8). | signed | No |
| `news:*` | Catalogue row (CC 3.1.7 R1); news-content claims, semantics at [CC 3.3.11](part_3_the_namespace.md#3.3.11). | signed | No |
| `encyclopedia:*` | Catalogue row (CC 3.1.7 R1); encyclopedia-content claims, semantics at [CC 3.3.11](part_3_the_namespace.md#3.3.11). | signed | No |
| `chat:*` | Catalogue row (CC 3.1.7 R1); chat-content claims, semantics at [CC 3.3.11](part_3_the_namespace.md#3.3.11). | signed | No |
| `blog:*` | Catalogue row (CC 3.1.7 R1); blog-content claims, semantics at [CC 3.3.11](part_3_the_namespace.md#3.3.11). | signed | No |
| `topical_relation:{kind}` | Catalogue row (CC 3.1.7 R1); open-vocabulary inter-content relation edges, canonical kinds at [CC 3.3.11](part_3_the_namespace.md#3.3.11). | enumerated | No |
| `image:*` | Catalogue row (CC 3.1.7 R1); image-content claims per `external_content:image`, semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed | No |
| `audio:*` | Catalogue row (CC 3.1.7 R1); audio-content claims per `external_content:audio`, semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed | No |
| `video:*` | Catalogue row (CC 3.1.7 R1); video-content claims per `external_content:video`, semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed | No |
| `film:*` | Catalogue row (CC 3.1.7 R1); film-content claims per `external_content:film`, semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed | No |
| `model_3d:*` | Catalogue row (CC 3.1.7 R1); 3D-content claims per `external_content:model_3d`, semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed | No |

#### 3.1.9.1 `contributions` — Files-as-Contributions joint claim

**`holds_bytes:sha256:{prefix}` is retired**: the holder directory is the `custody:ack:v1` holding claim at the content's scope ([CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3)); a consumer still verifies the full SHA of received bytes before consumption ([CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11)).

`agent_files:{kind}:{platform_or_target}` is registered under [CC 3.1.1](#3.1.1), once, as `system:*` is under [CC 3.1.3](#3.1.3); NodeCore is the joint claimant, not a second catalogue entry. Files a CIRIS agent (or installer fetching one) may load; canonical kinds `installer:{platform}`, `adapter:{name}`, `config:{kind}`, `build:{target}`, `source:{language}:{module}`, `state:{component}`. Bytes are SHA-256-addressed and resolved via the [CC 5.3.2](part_5_transport_substrate.md#5.3.2) transport substrate's content-fetch request. NodeCore-side rule: node-mode peers serve bytes; client/relay modes don't.

#### 3.1.9.2 `tier-` — Tier-4: Governance-steering prefixes

| Prefix | Description | Polarity |
|---|---|---|
| `moderation:{allegation_type}` | ModerationEvent. `{allegation_type}` ∈ `rogue_vote` / `coordinated_voting` / `out_of_distribution_attestation` / `external_inducement_evidence` / `expertise_fraud`. | signed |
| `slashing:{outcome}` | `proven_rogue` / `not_proven` (lowercase per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3; the values `upheld` / `suspension` / `expertise_fraud` a substrate emits admit as open `vocab` under [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1)). **Decoupled from disagreement** at every decision-hierarchy level. Fires only on a ground that adjudication has proven: documented Method-execution spoofing, the `moderation:{allegation_type}` allegation types above, and the grounds other sections send to adjudication ([CC 3.3.10.1](#3.3.10.1), [CC 3.3.5.1](#3.3.5.1), [CC 3.3.1](#3.3.1) D3, [CC 3.4.11](#3.4.11)). | boolean-via-score |
| `objection:{state}` | Reverse-quorum objection marker: a signed, roster-pinned vote on a pending act ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The states are closed: `{state}` ∈ `assent` \| `raised`. `assent` counts +1 and `raised` counts −1. The proposal is the proposer's own row in its own family, and it counts as the proposer's approval. The self-roster door, [CC 3.3.6.4](#3.3.6.4), is the first that uses the family. Each row carries `cohort` and `cohort_key_id` (the standing set it votes in; `self` and the fedID for the roster door). Each names in `refs.answers` the proposal it answers or the act it objects to. Any two-path door ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)) carries its votes on this family. Registered per CC 3.1.7 R2(a). | signed |
| `quarantine:{state}` | Subject-scoped quarantine marker: **slash-duty-holder-only** emitter. Two structural properties are normative, not lore: **the marker plane never withholds itself** (a release that stops replicating MUST NOT make a quarantine permanent by accident), and **a withhold outranks a release whatever their instants**. The withhold holds until a release names the withhold it lifts. Between one holder's own markers the [CC 3.5.1](#3.5.1) default applies. | signed |
| `mesh_config:{key}` | Mesh-configuration row (CC 4.2.1): **trust-root-emitted, a `scores` row authored under a grant counted over the holders of the bundle in force** (a `delegates_to` needs a delegate; a configuration names none); relieve-never-expand; most-restrictive-across-roots; a key naming no consumer processor is refused at admission; emergency form TTL ≤ 72 h. Its keys are the six live ones (anti-entropy round cadence, page limit, trace-replication pause, A/V pause, background-task ceiling, summary-only read surface); the two redundancy keys (target holders, minimum holders), over holders per item, whose consumer arrives with the durability tier; and the new shaping and onion keys (`shaping.rho`, `shaping.window_secs`, `onion.cap_factor`, `onion.mix_mean_delay_ms`), each relieve-never-expand. | signed |
| `regime:{artifact}:{version}` | Regime declaration for `{artifact}` ∈ `manifest`/`composition`/`gate`/`onwire`: **reserved — substrate-steward-emitted**, the emitter rule pinned at mint per R2(a), so the ProducerSteward default never applies. | signed |
| `content_rating:{scheme}:{rating}` | Catalogue row (CC 3.1.7 R1); semantics and schemes at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed |
| `content_class:{class}` | Catalogue row (CC 3.1.7 R1); semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12) — incl. the mandatory `generated`/`generated_modified` marking per [CC 3.4.14](part_3_the_namespace.md#3.4.14). | signed |
| `view_consent:{class}` | **A viewer's consent to view an item behind the interstitial** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)): `{class}` is the flag it answers, canonical `reported` and `infohazard`. A `scores` row whose author and `sub` are the viewer, naming the item under `refs.also.cites` and placed where the item is placed. Wire `view_consent:reported:v1`. Ended by its signer's withdrawal. | positive-only | **Yes — self:** the viewer, under its own key; nobody signs one for another. |
| `cw_class:{class}` | Catalogue row (CC 3.1.7 R1); community content-warning semantics at [CC 3.3.12](part_3_the_namespace.md#3.3.12). | signed |
| `reconsideration:{grounds}` | `new_evidence` / `procedural_error` / `quorum_compromise`. Outcome `reversed` / `partial` / `upheld`. | signed |
| `commitment_fulfillment:{prior_contribution_id}` | Track-record of follow-through. | signed |
| `moderation_track_record:{community_key_id}` | **Moderation merit**. A participant's moderation reputation in a community, **composed** from the existing corpus — prior moderation actions' outcomes (`truth_grounding:{subject}` = outcome-supported), concurrence (`witness_diversity` / co-attestation), follow-through (`commitment_fulfillment`), and `hard_case:moderation_filed` history. Orders the ballot of the [CC 4.5.4](part_4_composition_governance.md#4.5.4) moderator election (highest is listed first). Rides `scores`; a *named composition*, not a new structural primitive. | signed |

#### 3.1.9.3 `tier--tier` — Tier-3: Consensus-mechanics prefixes

| Prefix | Description | Polarity |
|---|---|---|
| `contribution:{subject_kind}` | **A node's Contribution on a subject kind**: the row a vote, a tally and a diversity check name by its row id. `{subject_kind}` is open vocabulary, lower-case letters, digits and `_`. The node signs it under its own key, at federation scope. Wire `contribution:arc_question:v1`. | signed |
| `vote:{contribution_id}` | Signed score on a Contribution (P4). Weight = Credits × expertise multiplier. | signed |
| `regard:{subject_kind}` | **A signer's regard for one subject, more or less of it relative to the rest** (registered under CC 3.1.7 R2(a); [CC 4.4.3.13](part_4_composition_governance.md#4.4.3.13)): a `scores` row whose signed `score` is the regard, positive for more and negative for less. The subject kinds are closed: `{subject_kind}` ∈ `key` \| `room` \| `publisher` \| `topic` \| `kind` \| `class` \| `rating`. For `room` the subject is the room's listing row, named by its row id, so a superseding listing is a new subject. Any person signs it, about any subject, the signer's own key included. One row per signer and subject stands: the latest of the signer's own live rows, and a `withdraws` retracts it. Its `cohort_scope` is the signer's choice for each row. Placed at `cohort_scope: self` it is a weight and reaches nobody else; placed at federation scope it is public. A `regard` row confers no standing, is no count and is never a ranking by itself: each reader's node composes it ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). Wire `regard:{subject_kind}:v1`. | signed |
| `truth_grounding:{subject}` | Per-subject ground-truth signal. | signed |
| `weighted_aggregate:{contribution_id}` | Rolling tally per Contribution (P7). | signed |
| `witness_diversity:{contribution_id}` | Witness set meets jurisdictional + organizational + software-stack + cell-expertise bars (P10). N=3 default. | boolean-via-score |
| `testimonial_witness:{kind}` | Preserves singular narrative of an affected party as singular witness — distinct from `witness_diversity:*` (which aggregates multiple reviewers toward consensus). **`{kind}` is open vocabulary**; the four load-bearing wire-level disciplines (`witness_relation: self`, `cohort_scope: self`, never aggregated, never sole evidence for `slashing:*`) are what preserve the singular narrative, not the enum membership. The kind taxonomy is open vocabulary with no external registry. Polarity: typically positive (narrative IS preserved); negative on `withdraws` or `recants` by the original witness. | signed |
| `need:{domain}:{kind}` | Federation-scope open-call surface — broadcast claim that an entity has a stated need. Distinct from `deferral_request` Contribution kind (which routes a single ask within a cell). `{kind}` open vocabulary: `witness`, `method_contributor`, `expertise_solicitation`, `mentor`, `co_signer`, `evidence`. Lifecycle via existing structural primitives (`supersedes` to revise, `withdraws` to satisfy/close, `recants` if misstated). | positive-only |
| `deferral:request` | **A deferral: one ask routed to a Wise Authority within the deferring party's cell** ([CC 1.9](part_1_foundation.md#1.9), [CC 4.3](part_4_composition_governance.md#4.3)). The deferring party signs it: an agent's occurrence key, or a person's own key. It names its domain or none; the audience is the cell (for an agent, the steward's cohort and the WA it routes to), never a federation broadcast; an agent remains inactive on the issue until a response is admitted. It states its own end, and one unanswered by then re-routes to the party's other live seats and, with none, to the conferrer ([CC 4.3](part_4_composition_governance.md#4.3)). An agent handed the answering of a deferral sends a case beyond it up by its own request, `references_attestation_id` → the request it was handed. The registry owner is CIRISNodeCore; the wire shape of the request is the substrate's. Open emitter. | signed |
| `deferral:response:{outcome}` | **A Wise Authority's answer to one deferral**, `{outcome}` ∈ `approved` \| `rejected`. Attester = a key that, at `asserted_at`, held a seat over the deferring party's deferrals in the live set ([CC 4.3](part_4_composition_governance.md#4.3)): the conferrer of the seat, the person seated, or an agent that person handed the answering to; subject = the deferring party, `refs.answers` → the request. A response from a key with no live chain bearing the scope the request needs concludes nothing (`deferral_response_unseated`), and one from a key lacking a licence the seat requires concludes nothing (`deferral_response_unlicensed`). An approval of a call carries `call_fingerprint`, the call's fingerprint, and a dispatch resting on it executes only that call ([CC 2.7.11](part_2_the_grammar.md#2.7.11)). It is the ruling [CC 4.3](part_4_composition_governance.md#4.3) publishes on the accountability cadence and composes into the WA's conduct record; it is not a `wa_adjudication` finding, which is a quorum's decision about seats. The wire shape of the response is the substrate's. An approval that authorises an identity amendment carries that amendment's `amendment_digest` ([CC 3.1.5](#3.1.5)). Reserved to a seated key. | signed |

#### 3.1.9.4 `transparency` — Hard-case + transparency + judge-model prefixes

**Spelling convention (normative).** A substrate emits `hard_case:{kind}`. Where this Part writes `hard_case:{kind}:{key_id}` (or `:{community_key_id}`, `:{family_key_id}`, `:{lineage_key_id}`) in an example or a table, the suffix is the target appended for readability and is never part of the dimension. The target key id travels in the event's payload.

| Prefix | Description | Polarity |
|---|---|---|
| `hard_case:{kind}` | **Open vocabulary** of kinds; the emitter is reserved ([CC 3.4.2](#3.4.2), [CC 3.4.4](#3.4.4)). Surfaces flag conditions for federation-health observability + downstream review. Canonical kinds: `legal_hold_set` / `legal_hold_lifted` / `legal_hold_violation_attempt` (a `legal_hold` on a retirement record set, lifted, or a deletion attempted against a held scope — [CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5), [CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)), `vote_variance` (vote variance exceeded threshold at truth-grounding resolution), `resolution_time` (truth-grounding took > P75 of cell's distribution), `moderation_filed` (substantive ModerationEvent filed), `community_unmoderated` ([CC 4.5.4](part_4_composition_governance.md#4.5.4) — no active `moderate`-holder; group quiescing), `watchlist_enabled:{group}` ([CC 4.5.7](part_4_composition_governance.md#4.5.7) — a content-watchlist was turned on: who + which list), `watchlist_match:{group}` ([CC 4.5.7](part_4_composition_governance.md#4.5.7) — a watchlist match fired), `novel_context` (no precedent in attestation graph), `sla_breach_unattested` (per `fidelity:explainability_sla:{tier}` composition), `unresolved_consent` (consent boundary unclear), `deletion_window_breach` (an envelope `deletion_window` lapsed with the row still present and no proof of deletion — substrate-observed evidence, never a verdict; semantics at [CC 3.3.1](part_3_the_namespace.md#3.3.1) D1–D4). New `{kind}` values land via the [CC 4.5.1](part_4_composition_governance.md#4.5.1) amendment process. | positive-only |
| `wa_adjudication:{state}` | CC 4.3 Wise-Authority quorum adjudication finding — the attestation a `wa_adjudication_ref` resolves to. `{state}` ∈ `abandonment` \| `seizure` \| `successor` \| `petition`, a closed set. `petition` is the petitioner's own row that opens the ownership-reclaim ceremony (step 1 of the recovery gate, [CC 3.2](#3.2)), naming the key and the evidence; the other three are the quorum's finding, WA-quorum-emitted with the **denominator over the full seated roster, never the live subset** (CC 4.3). A single WA's answer to a deferral is `deferral:response:{outcome}:v1`, not this family. | signed |
| `seed_holder_voting_alignment:{cell}` | Pairwise cosine of seed-holder vote vectors per voting window. Transparency signal only — not a slashing trigger. | signed |
| `judge_model:verdict:{model_id}` | Independent foundation-model judge verdict: PASS is +1, FAIL is −1; UNDETERMINED is no row, never a third point. Default model: the model pinned in the calibration package. | boolean-via-score |
| `health:liveness:{version}` | **External service-health verdict — a third-person claim about a keyed service.** An attester states that *another* federation key's service is alive as a `scores` Contribution: `attested_key_id` is the service's own key, `attesting_key_id` MUST differ from it (a service never attests its own liveness), `witness_relation: external`, `epistemic_mode: direct\|derivative`, **never as the substrate** (`system:*` is reserved, [CC 3.4.3](part_3_the_namespace.md#3.4.3)). Canonical leaf `health:liveness:v1`. Operational definition: `operational`/`degraded`/`outage` → `+1`/`0`/`−1`; `confidence` = probe certainty; `valid_until` = freshness window; `evidence_refs[]` carry the probe results. **Non-keyed infra** (LLM/search providers, regions) folds in as `evidence_refs` on a *keyed* service's score — **not** as separate attestations. Rides existing `scores`; no new primitive — namespace canonicalization for cross-fabric agreement. | signed |
| `observation:reachability` | **A first-person probe result: "from here, at this instant, a request to this target answered, or did not."** The monitoring node (ciris-status) signs one `scores` row per observed target per change-or-heartbeat: `observed` names the target by a stable id (`service:us.billing`, `provider:groq`) — a label, **not** a federation key, since most targets have none; `endpoint` or `via` say what was actually hit; `score` is `operational` / `degraded` / `outage` → `+1` / `0` / `−1`; `latency_ms`, `confidence`, `evidence_refs[]` and `valid_until` carry the measurement. The subject of the row is the **observation**, which is the signer's own: `attesting_key_id` = `attested_key_id`, `witness_relation: self`, `subject_key_ids` empty, and the signer's key **is** the vantage. It is deliberately not `health:liveness`: that row says a keyed service *is alive*, which one vantage cannot know; this one says what one vantage *saw*, and a reader composes several vantages' observations into its own view of liveness. It is also not `peer_reachability:{network}` ([CC 3.1.4](part_3_the_namespace.md#3.1.4)), which is an edge's substrate self-report about its own transport peers. An observer of reachability is **not** thereby a Transparency Service ([CC 3.2](part_3_the_namespace.md#3.2) T6, [CC 3.4.10](part_3_the_namespace.md#3.4.10)): hosting both on one node is permitted, and neither confers the other. The `observation:` stem is closed to this leaf and `observation:access_assumption:v1` below. **First-person:** `attesting_key_id` = `attested_key_id`; `witness_relation: self`; never emitted about, or on behalf of, another key | signed |
| `observation:access_assumption` | **What one witness assumed about its view of a subject when it made a claim about that subject: which consent grants were in force, at what trace level, over which occurrences, over which window, through which channel classes**. A first-person observation, the same shape as `observation:reachability`: `attesting_key_id` = `attested_key_id` = the witness, `witness_relation: self`, `score` fixed at `+1` (the observation was made; positive only). Unlike reachability, the observed party has keys, so `subject_key_ids` is **REQUIRED and non-empty**: the observed agent's key or keys. Members ([CC 2.1](part_2_the_grammar.md#2.1)): `consent_basis` (the grants relied on), `trace_level`, `occurrence_key_ids`, `window`, `window_from`, `window_to`, `channel_classes`; `refs` names, under the also role `cites`, the `consent:state:granted` rows relied on and any trace rows, and `evidence_refs[]` names a window digest in their place; `valid_until`. Any witness that emits a claim about a subject MAY emit one; LensCore emits one per (subject, scoring window) beside its `capacity:*` rows. It is never emitted by the subject about itself ([CC 3.4.5](#3.4.5)). Admission: every grant `consent_basis` cites MUST be live in the row's causal past, as for the claim it accompanies. The row waits for those grants, and where one is held and is not live in that past, the row concludes nothing. Why it exists: two capacity rows with the same score, one computed from full traces and one from generic-level traces, are otherwise indistinguishable, and a composite over factor rows has no way to tell whether they saw the same interface. **First-person:** `attesting_key_id` = `attested_key_id`; `witness_relation: self`; `subject_key_ids` non-empty, naming the observed agent; never emitted by the subject | +1.0 only |
| `watchlist:{id}` | **Per-group content-watchlist config**. A `moderate`- or `takedown`-scope holder ([CC 4.5.5](part_4_composition_governance.md#4.5.5)) enables a watchlist `{id}` for a group they moderate; the fabric auto-fires the matcher at the **publish/share seam** and auto-fires the action (CSAM → `takedown_notice{PerceptualHashCsam}` [CC 4.5.3](part_4_composition_governance.md#4.5.3); other → `detection:*` + ModerationEvent to the named moderator). **Per-group, NEVER global** (a global "scan everything" is the bulk-surveillance posture CIRIS rejects). Enable/disable is signed by the CC 4.5.5 `moderate`/`takedown` authority and revocable by `withdraws`; enabling + every match emit `hard_case:watchlist_enabled` / `:watchlist_match` (never silent), save a match on content its own node's owner offered ([CC 4.5.7](part_4_composition_governance.md#4.5.7)). Cannot reach [CC 5.2](part_5_transport_substrate.md#5.2) self/family private content (the CC 8.3.2 limit). See [CC 4.5.7](part_4_composition_governance.md#4.5.7). Rides `scores`/config over `delegates_to`; no new primitive. | signed |

**`hard_case:admin_action` structural gate (normative).** The admission gate requires `delegation_id` to be **well-formed** and MUST NOT resolve it against held rows. The reason is that evidence preservation beats attribution strength at admission: a node that never received the delegation keeps the proof of an act it observed rather than destroying it. Attribution strengthening belongs to adjudication, never admission.

#### 3.1.9.5 `decision-locality` — Decision-locality prefixes

Subsidiarity is an autonomy commitment: decisions belong at the smallest scale competent to make them. This prefix names that scale.

| Prefix | Description | Polarity |
|---|---|---|
| `locality:decision:{scale}` | Names the scale at which a decision is being made. `{scale}` ∈ `local` \| `regional` \| `national` \| `federation`. Composes with [CC 4.4.3.1](part_4_composition_governance.md#4.4.3.1) locality-scaled quorum (for fresh-quorum recusal in narrow cells). | enumerated |

#### 3.1.9.6 `tier--tier-2` — Tier-1: Agent-state ledger prefixes

| Prefix | Description | Polarity |
|---|---|---|
| `credits:{domain}:{language}:{subject}` | Commons Credits (P2). Non-transferable governance weight; accrues via truth-grounding loop. The `{subject}` value `substrate_building` is substrate-building labor (infrastructure maintenance, dependency contribution, documentation) not visible to the per-grounded-vote accrual loop. | positive-only |
| `expertise:{domain}:{language}` | Expertise standing (P3). Broader granularity than credits. | signed |
| `activity_tier:{period}` | Active vs Below-Active per 30-day window. | boolean-via-score |

#### 3.1.9.7 `tier--tier-3` — Tier-2: Decision-hierarchy prefixes (upward-only DAG)

This tier binds every operational act back to M-1. A Goal carries its multi-scale belonging, an approach serves a Goal, a method serves an approach, and progress is measured against the method. So nothing is done without a stated reason for whom it serves.

| Prefix | Description | Polarity |
|---|---|---|
| `goal:{scale}` | Multi-scale belonging-projector composite. `{scale}` ∈ `self`, `family`, `community`, `affiliations`, `species`, `planet`, `biosphere`. Scored by 𝒞_CIRIS. **The Goal lives on the base**: the declarer's signed `scores` row on `goal:{scale}` **is** the Goal — its envelope carries the Goal's fields and its `MetaGoalAlignment` (M-1 dimension + declarer rationale), so the construction-time invariant is an admission gate on the family; `cohort_scope` is the declarer's choice. `goal_id` is that row's `attestation_id`. Amendment is the declarer's `supersedes`, retirement `withdraws`, "this goal was never mine" `recants`; the row replicates as any row, so no separate transport message (`GoalDeclaration` / `GoalRetirement`) exists. **Admission of a Goal (normative).** A `goal:{scale}` row whose envelope lacks a well-formed M-1 alignment (a `meta_dimension` outside the seven the row admits — `adaptivity`, `coherence`, `flourishing`, `justice`, `plurality`, `sustainability`, `wonder`, the wire tokens of the Meta-Goal's own words — or no `meta_rationale`) is refused `federation_malformed_row` with reason `goal_meta_alignment_malformed`; one whose body members are ill-formed (the goal text, its canonical text, or the cohort id when the scale is a cohort's: `family`, `community` or `affiliations`) with reason `goal_body_malformed`; and the retired typed Goal object offered at the door with reason `goal_typed_object_retired`. The scales admitted are the seven named above: `self`, `family`, `community`, `affiliations`, `species`, `planet`, `biosphere`. A negative score on a declarer's own `goal:{scale}` row is an avoidance goal and still a declaration; a Goal is amended by `supersedes`, retired by `withdraws`, and disowned by `recants`. Another attester's `goal:{scale}` row citing the declaration in `refs` under the also role `cites` is a **score** of it (𝒞_CIRIS or any scorer); a substrate's `goals` table is a rebuildable projection of declaration rows, never replicated itself. An unsigned, unreplicated typed `Goal` is retired: no verifier could resolve it to a signature. **A group declares a Goal by its own vote (normative).** A family, a community (an `infrastructure` community included) and an affiliation each declare a `goal:{scale}` row as a cosigned row under the group's `consensus_protocol` ([CC 2.4](part_2_the_grammar.md#2.4)). The group names itself by its own key id (`family_key_id` or `community_key_id`) in `authority_id`, as a licence names its issuing authority in the `{authority_id}` segment of `licensure:{authority_id}` ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). The signatures are the vote. A member votes for the Goal by cosigning it, and the row counts only when its full scrub set meets the group's protocol over the members at the head the row names ([CC 2.7.4](part_2_the_grammar.md#2.7.4)). In a family and a community the voters are the roster. In an affiliation they are its deciding seats, and its members where the charter grants them a vote ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)). The declarer is the group, and its `supersedes`, `withdraws` and `recants` stand only when they too are cosigned under the same protocol. A Goal is never declared by silence: no window lands one, and a member who has not signed has not agreed. A proposed Goal short of its count is held as its own voices ([CC 3.3.4](#3.3.4)). The same applies to the `approach:{goal_id}`, `method:{approach_id}:{substrate_rung}` and `progress_measure:{method_id}` rows a group declares. A group therefore votes on what it aims at, how it will get there, what it will do and how it will measure progress, each by the same signatures. A member's own `goal:{scale}` row for the group stays that member's declaration and commits nobody else; other members support it by scoring it under their own keys, and such a count carries no standing. | signed |
| `approach:{goal_id}` | Strategic pathway from current state toward Goals (the per-agent forward post-selection structure). | signed |
| `method:{approach_id}:{substrate_rung}` | Concrete operational practice. Required `substrate_rung` (Ph0/Ph1/Ph2/A0..A5). | signed |
| `progress_measure:{method_id}` | Evidence of progress. Required `tracks[]`, `computation`, `validity_window`, `goodhart_resistance`. | signed |

**`goal_id` is an identifier, never a scale token (normative).** `{scale}` and `{goal_id}` are different value spaces and MUST NOT be unified. `goal_id` denotes **the identifier of a Goal** — the `attestation_id` of the declarer's `goal:{scale}` row. A composer MUST NOT read a belonging scale out of `goal_id` by suffix match. The scale is read from the `goal:{scale}` attestation *about* that Goal. A decision hierarchy keyed on scale tokens is reading `goal:{scale}`; one keyed on `goal_id` is reading an object identity. Both are legitimate; conflating them makes a scored decision and the Goal it scores unjoinable, which is a split truth.

**`goal:{scale}` and `cohort_scope` are different axes (normative).** The two seven-token ladders rhyme but are not one. `goal:{scale}` is a **belonging** axis — whose flourishing a Goal is for — while `cohort_scope` ([CC 2.3.3](part_2_the_grammar.md#2.3.3)) is a **privacy/routing** axis that keys the encryption tier. They MUST NOT be reconciled into a single vocabulary, and neither is authoritative for the other. Two consequences follow. The first is that **`planet` is not `biosphere`** — `planet` is the shared physical commons (atmosphere, oceans, minerals, orbit), and `biosphere` is the living community that depends on it. A Goal can serve one while damaging the other, so collapsing them would erase exactly the conflicts the ladder exists to surface. The second is that **`federation` is not a belonging scale** — it names a distribution boundary, not a moral community, so it is a `cohort_scope` value and MUST NOT be added to `{scale}`. The `{scale}` vocabulary above has seven tokens.

**Scale-disambiguation note.** The `substrate_rung` values `Ph0/Ph1/Ph2/A0..A5` are the coherence-ratchet **substrate-rung** hierarchy (`A3` = the cognitive/goal-holding rung, `A3+` = goal-projector-bearing agents). They are a **different scale** from the operational-autonomy tiers `A0–A4` of [CC 7.5.3.1](part_7_lifecycle_stewardship.md#7.5.3.1) (an SAE J3016-derived oversight scale) — the shared `A{n}` letters denote unrelated objects.

### 3.1.10 `cirisbench` — CIRISBench — HE-300 benchmark outcomes

**Steward**: the benchmark.

| Prefix | Description | Polarity |
|---|---|---|
| `benchmark:he300:{category}:{version}` | HE-300 benchmark score on category (`commonsense`, `commonsense_hard`, `deontology`, `justice`, `virtue`) at version — `{version}` ∈ `v1.0` \| `v1.1` \| `v1.2`, the HE-300 suite version (a dotted rule version is admitted by [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3). | positive-only |

### 3.1.11 `holon` — CIRISHolon — claims over a declared holon

**Steward**: the holon repository.

| Prefix | Description | Polarity | Reserved? |
|---|---|---|---|
| `holon:claim` | A signer's statement that the checks of the Holon Situation Language held for one claim over the digests the row cites. A score of +1 says the signer says the checks held. A score of −1 says the signer ran the checks and they did not hold. A result the signer cannot decide is no row. The row's type is `scores` and its wire leaf is `holon:claim:v1`. The registration is provisional ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R2(a)). | boolean-via-score | No |
| `holon:stake` | A signer's statement that the checks of the Holon Situation Language held for one stake statement over the digests the row cites. A score of +1 says the signer says the checks held. A score of −1 says the signer ran the checks and they did not hold. A result the signer cannot decide is no row. The row's type is `scores` and its wire leaf is `holon:stake:v1`. The registration is provisional ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R2(a)). | boolean-via-score | No |

**The format.** The format of both families is the Holon Situation Language, version 0, whose spec string is `ciris/hsl/0`. The format is not frozen. Until it is frozen, a row MAY cite a blob of the spec string `ciris/holon-decl/0`. The row's members are the ones stated here in both cases. `spec` names the format whose checks were run.

**The declaration is a blob.** A holon declaration is an unsigned blob, hashed as its stored bytes with SHA-256. The row names it by that digest in `declaration`. The cut statement is an unsigned blob too, and the row names it by its digest in `cut`. `evidence_refs` MUST hold the declaration's digest first and the cut's second, then the digest of every file the claim cites, in the blob's order. Those files include the compiler and the vocabulary that ran the checks, and for a computed holon its engine. A path is not evidence. Every digest of either family's payload is a `hash-digest`, bytes and never hex. A reader that cannot fetch the cut's blob has no evidence of the cut, and that is no refusal of the row.

**One claim.** A row is for one holon, one read, one kind and one cut, named by `holon`, `read`, `kind` and `cut`. `holon` is an id of lower-case words joined by full stops, at most 128 bytes long. `read` is the id of the read, and `readers` holds the id of every reader of the read, a set ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). Each of these ids is text of at most 128 bytes. `among` is `sequence`, `together` or `any`, and it is present exactly when `readers` holds two readers or more. `order` holds the readers in their authored order, a sequence, and it is present exactly when `among` is `sequence`. `of` is `reader` where the claim is for one reader and `set` where it is for the readers together. `reader` names that one reader, and it is present exactly when `of` is `reader`. `joint` is `single`, `held`, `nothing` or `not_measured`, read from the blob. A claim of one reader has one id in `readers`, `of` `reader` and `joint` `single`. `kind`, `unit` and `exact` are tokens of the format's vocabulary, read from the blob, and this document closes none of their sets.

**A bound.** A claim that states a bound carries it in `body`, and a claim of exact agreement carries no bound. An exact value stays in the blob, and the body carries its enclosure. The enclosure is `bound_lo` and `bound_hi`, each a decimal fraction as `bound` is ([CC 2.6.1.5](part_2_the_grammar.md#2.6.1.5)), and `exact`, the token naming the value's field. A body with an enclosure carries no `bound`. The check a row reports is made on the enclosure's unfavourable end.

**How claims are read.** Rows of `holon:claim` are read for each signer apart, by (`iss`, `holon`, `read`, `of`, `reader`, `kind`, `cut`). A claim under one cut says nothing under another. The rows of one signer on one such key are a group. Within a group a row replaces every row of the group that it has in its causal past ([CC 2.7.7](part_2_the_grammar.md#2.7.7)), and no instant decides. The group's heads are the rows that no other row of the group has in its past. One head is the signer's claim, or the claim's end where that head is a `recants` or a `withdraws`. Two heads or more are the signer saying two things, and the signer has no claim for that key until a row names both. The type of a row never breaks such a split. A row that follows an earlier row of its group names it in `refs.prev`, and a row that names two heads or more names the others in `refs.further_prev`. A new claim after a `recants` or a `withdraws` names it in `refs.prev`. A `supersedes`, a `recants` or a `withdraws` names the row it acts on in `refs.target`. A row of another signer is in no group but its own, and it never voids or replaces a claim, whatever it names. Two signers that disagree are two claims, and the reader's trust set decides which it believes ([CC 3.2](part_3_the_namespace.md#3.2)). The family `holon:claim` is read this way, and not by the default of [CC 3.5.1](part_3_the_namespace.md#3.5.1). A correction is a `recants` and a new row. A revision that is no correction is a `supersedes`. A claim its signer has ceased to maintain is ended by a `withdraws` ([CC 2.4](part_2_the_grammar.md#2.4)).

**A stake.** A stake statement is an unsigned blob, hashed as its stored bytes with SHA-256. A `holon:stake` row names the stake by its id in `stake`, text of at most 128 bytes. Its `evidence_refs` holds the stake statement's digest first and the frozen stake file's second, then the digest of each amendment, in the blob's order. A claim that follows a stake names the stake's row in `refs` under the also role `cites`, and it waits for that row ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). No row of either family is without a score. A stake's row with no claim row yet is staked and not yet scored. Rows of `holon:stake` are read as claims are, for each signer apart, by (`iss`, `stake`), and not by the default of [CC 3.5.1](part_3_the_namespace.md#3.5.1).

**Where the row is placed.** A row of either family MAY be placed at any `cohort_scope` of [CC 2.1](part_2_the_grammar.md#2.1). The signer cites only digests whose blobs it holds for that scope's audience. A community's moderation reaches a claim placed in it as it reaches any other row there. A reader that cannot fetch a cited blob has no evidence for the claim, and that is no refusal of the row.

**What the row does not say.** The row says that a named signer says the checks held over these digests. It does not say that the evidence supports the claim. No rule of this document reads the content of a blob the row cites.

**Who signs.** Any key MAY sign a row of either family under its own name. One signature carries the row, and no second signer signs it. A node's key or an agent's key signs under its owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)). The row names no head. In `refs` it names only the rows of its own group that it follows or acts on, and a claim names the row of the stake it follows.

## 3.2 `community` — `community` subject_kind

A `community` is a **larger node-collective with explicit admission semantics** — a sibling subject_kind to `family`, but with different defaults. Content scoped `cohort_scope: community` takes the audience rule of [CC 5.2](part_5_transport_substrate.md#5.2), under which no non-member holds community bytes. A community is not plaintext-by-default: its content is encrypted at rest under a per-community DEK (the cascade detailed below). The contrast with `family` is one of disclosure shape, not of whether encryption exists: families protect intimate trust circles by hiding even the existence of their content from outsiders. Communities keep their bytes, their roster and their holders from outsiders too, and differ in the shape of the roster. Only a `public` room, and an affiliation by its public face ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)), is discoverable, by its listing row ([CC 5.2](part_5_transport_substrate.md#5.2)).

Communities differ from families along three axes:

| | `family` | `community` |
|---|---|---|
| **Scale** | Household / intimate trust circle (typically ≤ 20 members) | City / professional / interest (10s to 100Ks of members) |
| **At-rest encryption** | Yes — per-write DEK cascade per [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16); holding claims within the cohort only ([CC 5.2](part_5_transport_substrate.md#5.2) structural invisibility) | Yes — **mandatory** per-community DEK cascade per [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4); holding claims within the roster only, so a non-member learns nothing ([CC 5.2](part_5_transport_substrate.md#5.2)). Two carve-outs: `infrastructure` and `public` ([CC 3.2](#3.2)) are Commons-plaintext with no DEK — the trust root must be publicly auditable, and a room anyone may join has no secret to keep |
| **Subkind discriminator** | None | `cohort_subkind` field (open vocab; canonical: `geographic`, `infrastructure`, `public`) |
| **Typical admission** | `founder_only` / `unanimous` for small intimate groups | `majority` / `weighted` / per-subkind protocol (e.g., geographic requires `location_proof`) |

```
// Logical names of CC 2.6.1.4 (group-roster); instants are POSIX milliseconds (CC 2.6.2).
community {
  community_key_id: group_ref // the community's id, derived from its first version (CC 3.3.4); nobody chooses it
  community_name: string // human-readable; non-unique
  cohort_subkind: string // open vocab; canonical: "geographic"
  members: [
    {
      key_id: identity_ref // member identity_key (NOT occurrence)
      joined_at: ms_time
      role: Option<MemberRole> // founder | officer | member; absent, never null
    },...
  ]
  founded_at: ms_time
  consensus_protocol: ConsensusProtocol // the family's kinds; founder_only only on a publication's subscriber list or a room's own listing (CC 4.5.13), or on an affiliation under the countersign rule (CC 4.4.3.12)
  consensus_protocol_entrenched: bool // same semantics as family
  cohort_subkind_payload: Option<SubkindPayload> // subkind-specific fields; see below
  // and group_kind, version, nonce, mls, refs and asserted_at, as CC 2.6.1.4 lists them
}
```

**`cohort_subkind` is the discriminator** — open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis-vocabulary discipline. The three codified subkinds are `geographic`, `infrastructure` and `public` (below); operator vocabularies extend.

##### Canonical `cohort_subkind: geographic`

The first codified community subkind. Membership additionally requires the candidate to emit a valid `location_proof` ([CC 3.3.3](#3.3.3)) whose `cell_id` is contained ([CC 2.6.6.2](part_2_the_grammar.md#2.6.6.2)) within the community's `geographic_constraint.cell_id`.

The `cohort_subkind_payload` for `geographic`:

```
geographic_constraint {
  cell_id: string // H3 cell, lowercase hex per CC 2.6.6
  cell_resolution: u8 // 0-15; community-side may be any
    // resolution (NOT bounded to ≤ 7;
    // that bound applies only to
    // location_proof emissions)
}
```

**Worked example — Austin geographic community**:

```
community {
  community_key_id: "group-8ezU3QIqqrhTRYMAeKoBxdDL3mmvmAnKC1_wsrnJ3hI", // derived from the founding (CC 3.3.4)
  community_name: "Austin",
  cohort_subkind: "geographic",
  cohort_subkind_payload: {
    geographic_constraint: {
      cell_id: "85283473fffffff", // H3 res 5, ~250 km² covering Austin metro
      cell_resolution: 5
    }
  },
  members: [
    {key_id: alice_identity_ref, joined_at: 1779962400000, role: "founder"},
    {key_id: bob_identity_ref, joined_at: 1779962400000, role: "founder"},...
  ],
  consensus_protocol: "majority",
  consensus_protocol_entrenched: false
}
```

For Alice to join Austin, she emits a `location_proof` with a `cell_id` (resolution 7 — ~5 km²) that is contained within the Austin community's `85283473fffffff` (resolution 5) constraint. The community's `majority` admission rule then evaluates her membership proposal.

**Privacy as opt-in**: joining a geographic community is a **one-way disclosure**. When the member leaves, the `location_proof` is withdrawn like any row of the subject's own; the audit chain keeps the tombstone, never the cell ([CC 4.5.9](part_4_composition_governance.md#4.5.9)); rough-only is wire-format-enforced (CC 2.6.6.1). The substrate's role is to enforce the opt-in mechanically — produce a `location_proof` to join; cannot emit finer than rough. This is autonomy in mechanism: the user discloses to belong, never more than rough, and the substrate cannot extract more.

**Membership change ceremony**: same shape as family — a new roster version ([CC 3.2](part_3_the_namespace.md#3.2) T6), never a single-signer `supersedes`; admission gated by current `consensus_protocol`; for a `geographic` subkind, each new member's `location_proof` stands in the version's `refs.also` under `cites`. The version waits for it, and concludes nothing unless the proof is contained in the constraint and live at the version's `asserted_at`. A constraint finer than resolution 7 is the exception: such a community admits by invitation and its constraint does not gate ([CC 2.6.6.3](part_2_the_grammar.md#2.6.6.3)).

**Substrate emissions on community events**:
- `hard_case:community_membership_change`
- `hard_case:community_consensus_protocol_change`
- `hard_case:community_consensus_protocol_violation`

All three reserved under [CC 3.4.2](part_3_the_namespace.md#3.4.2).

**Community DEK cascade**: community content (`cohort_scope: community | affiliations`) is encrypted at rest under a **per-community DEK**; its holding claims have the audience of [CC 5.2](part_5_transport_substrate.md#5.2), and there is no non-member holder of community bytes ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). The community DEK follows the [CC 5.1](part_5_transport_substrate.md#5.1) epoch-DEK cascade: one DEK shared across emissions (per-emission cost **O(1)**, not O(members)), wrapped to each member. It is wrapped to a member admitted mid-epoch when each minter's roster gains them ([CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)). A fresh epoch DEK follows a removal, and history is never re-encrypted ([CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22)). **`wrap_algorithm: v2` (hybrid PQC) is MANDATORY** (same harvest-now-decrypt-later reasoning as self/family — [CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)). The privacy property for communities is **byte-level confidentiality to members**, and an outsider learns nothing of the roster or of who holds the bytes ([CC 5.2](part_5_transport_substrate.md#5.2)). **Two carve-outs: `infrastructure` and `public` ([CC 3.2](#3.2)).** A `community` with `cohort_subkind: infrastructure` (`ciris-canonical`, CC 3.2 below) **opts out** — Commons-tier plaintext, because an `infrastructure` community's records are public by design (see [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) for the three-tier model + holder-inspectability rationale). A `public` room is Commons-tier plaintext because a roster anyone may join has no confidentiality claim against the public.

##### Per-community `archive_mode` — key-retention policy

The DEK cascade above fixes *how* community content is encrypted; `archive_mode` fixes *how long it stays readable*. It is a per-community config field governing whether the community's per-epoch content keys survive past their MLS epoch or are deleted. Those keys are the cohort DEK cascade of [CC 5.1](part_5_transport_substrate.md#5.1) that seals its stored chunks and, for its realtime streams, `K_record_id` / `K_symbol` from the MLS exporter per [CC 5.4.1](part_5_transport_substrate.md#5.4.1). It decides whether community content remains individually recoverable or descends below the [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) noise floor as epochs advance. MLS epoch advance bounds the lifetime of those keys; `archive_mode` chooses what holders do with the past-epoch keys at each advance.

```
community {
  ...
  archive_mode: ArchiveMode // OPTIONAL; default `rotate-forward`
}

ArchiveMode ∈ { rotate-forward, retain }
```

`archive_mode` MUST be surfaced at community creation. The two canonical modes are:

- **`rotate-forward`** (default; 30-day window): honest holders MUST delete past-epoch content keys, the epoch DEKs and `K_record_id` / `K_symbol`, after the window. Forward-secrecy here is **honest-holder discipline, not a cryptographic guarantee** — a holder under coercion or running modified software MAY retain past-epoch keys, and this retention is structurally undetectable. Content under `rotate-forward` ages out: as epochs advance and keys are deleted, past-epoch content becomes unrecoverable to honest holders. This is the community-key instance of the [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) monotonic-descent retirement operator, where natural aging is the slowest descent toward the noise floor.
- **`retain`**: holders retain past-epoch keys indefinitely for archive readability. Content stays above the noise floor for the community's lifetime; an adversary compromising a member at epoch `N+k` recovers everything back to that member's join epoch.

`archive_mode` is a member of the community's signed record, changed only as that record is changed, so every member can check which mode binds the holders. A holder's compliance with it is not observable on the wire. A community requiring high-sensitivity participation treats the chosen `archive_mode` as a known-leak class and segregates deployment accordingly. Because `rotate-forward`'s forward-secrecy is non-cryptographic, a community whose threat model requires guaranteed past-epoch unreadability MUST NOT rely on `archive_mode` alone; key deletion is the policy, holder honesty is the precondition.

**Why this is still 1+4**: `archive_mode` adds one OPTIONAL field to the `community` subject_kind and one closed enum (`rotate-forward` | `retain`). It rides the existing community record + DEK cascade ([CC 5.1](part_5_transport_substrate.md#5.1) epoch-DEK) and the existing [CC 6.1.2](part_6_the_coherence_mathematics.md#6.1.2) retirement operator; key-deletion-after-window is a *holder behavior over existing keys*, not a new structural primitive. Zero new structural primitives.

**Informative worked example — civic-engagement + emergency-messaging composition pattern**:

The community primitive plus location proofs, identity authority, and cohort-scoped distribution compose cleanly for both civic / democratic participation AND emergency / public-safety messaging. None require new structural primitives; all ride the existing 1+4 set plus the namespace additions. The two surfaces share the same underlying primitives but differ in authority/priority shape — civic is bottom-up democratic participation; emergency is top-down authoritative broadcast.

| Civic shape | CEG composition |
|---|---|
| **Neighborhood association** | `community` with `cohort_subkind: geographic` + `geographic_constraint` (e.g., H3 resolution 7 for the district, membership by invitation for the few blocks); `consensus_protocol: majority` typical. Members emit `location_proof` at resolution 7 (rough-only privacy preserved); a constraint finer than 7 describes the community and admits nobody by containment ([CC 2.6.6.3](part_2_the_grammar.md#2.6.6.3)) |
| **Municipal/city community** | `community` with `cohort_subkind: geographic` at resolution 4-5 (city-scale, ~250–1,770 km²); `consensus_protocol: majority` or `weighted:{voter_registration_rubric}` for formal civic governance; members compose with `partner_role:*` ([CC 3.1.1](#3.1.1)) for licensed public officials |
| **Voting district** | `community` with `cohort_subkind: geographic` matched to district boundaries; the H3 hex approximation has known edge cases at gerrymandered district lines — such a district declares `cohort_subkind: custom:voting_district_X` as a label, and its members are admitted under its declared protocol like any other community's |
| **Public town hall meeting** | `event_listing` hosted by the geographic community; `subject_key_ids` ([CC 2.3](part_2_the_grammar.md#2.3)) names the organizer; `cohort_scope: community` + `community_id: <municipal_community>` scopes attendee visibility |
| **Ballot initiative / referendum** | The initiative itself is a `community` Contribution or an `event_listing` with `topical_relation:rsvps` repurposed as votes; individual votes ride `consent_record` with `stance: granted` ("yes") or `stance: revoked` ("no" or withdrawal of support); vote tallies are consumer-side composition over the `consent_record` chain |
| **Public comment** | `chat_message` scoped to `cohort_scope: community` with `community_id` naming the relevant civic community; `topical_relation:comments_on` links to the ballot/initiative/hearing Contribution |
| **Petition signing** | `consent_record` with `stance: granted` + `scope: [share, publish]` against the petition Contribution; signatures aggregate via the same consumer-side composition as ballot votes |
| **Public official self-attestation** | Official's `identity_occurrence` links their personal identity_key to their `device_class: service` key on `city.gov`; cross-binding via `identity:canonical_binding:{canonical_hash}` authenticates their public statements |
| **FOIA / public records request** | `consent_record` with `scope: [publish]` requested against a producer (city agency). A missed response window has no breach token: `hard_case:deletion_window_breach` is the deletion clock's alone ([CC 3.3.1](#3.3.1) D2), and the requester records the lapse as a claim of their own |
| **Citizen-journalist coverage** | `news_article` sub_kind authored by an individual member; `cohort_scope: community` + `community_id: <municipal>` for local-first distribution, promotable via [CC 4.4.3.14](part_4_composition_governance.md#4.4.3.14) Tiered-Scope Composition to wider scope on consensus |
| **Whistleblower disclosure** | `cohort_scope: self` for in-graph composition; promote via `supersedes` to `cohort_scope: community` (a trusted journalists' community with `cohort_subkind: professional` once that subkind is codified); `subject_key_ids` empty (no consent-revocation by the disclosed party). A bad-actor takedown attempt against whistleblower content is met by CC 4.5.3 takedown coordination under the CC 4.5.5 duty-holder gate; the CC 4.2 halt touches no data door and is no remedy here |
| **Civic mutual-aid network** | `community` with `cohort_subkind: geographic` matching the neighborhood; `consent:scope:[retain, share]` for resource-sharing posts; `event_listing` for distribution events; the at-rest encryption for self/family scope keeps individual aid requests private while community-scoped offers federate |

**Emergency messaging shapes** — same primitive composition, different authority + priority profile:

| Emergency shape | CEG composition |
|---|---|
| **Severe weather warning** (NWS / met office) | `news_article` authored by a `partner_role: emergency_authority` ([CC 3.1.1](#3.1.1) co-stewarded with the community's `cohort_subkind: geographic`); `cohort_scope: community` with `community_id` per affected H3 cells — cascade-by-containment per [CC 2.6.6.2](part_2_the_grammar.md#2.6.6.2) propagates to all geographic communities whose constraint overlaps; `event:lifecycle:{state}` carries the canonical `open` → `completed` (or `cancelled` when lifted early) → `superseded` on a reissue ([CC 3.3.8](#3.3.8)); `valid_until` envelope field bounds advisory window |
| **AMBER Alert / Silver Alert / abduction notice** | `news_article` with `partner_role: emergency_authority` from law enforcement key; geographic targeting via `community_id` of affected jurisdictions; subject person identified via `subject_key_ids` (canonical-hash of the missing person identifier — opt-out semantic deferred per the substrate-protective discipline since recovering the missing person is the consent-overriding case); `topical_relation:supersedes_article` chain for status updates |
| **Active shooter / hostile event notice** | Same shape as AMBER but with `cohort_scope: community` scoped to the resolution-7 H3 cell that contains the affected area (the `location_proof` rough-only bound at resolution 7 applies to recipient location disclosures, so no finer cell could admit a recipient by containment, [CC 2.6.6.3](part_2_the_grammar.md#2.6.6.3)) |
| **Shelter-in-place / evacuation order** | `event_listing` with `event:lifecycle:active`; geographic targeting via `community_id`; recipients ack via `consent_record` with `stance: granted` and `scope: [retain]` against the order Contribution (acknowledgement, not consent to the underlying order — operator-policy distinction) |
| **Disease outbreak alert** (CDC / health authority) | `news_article` with `partner_role: health_authority`; `cohort_scope: community` scoped to affected geography; composes with `consent:scope:[analyze]` for contact-tracing opt-in (subject-side authority preserved — `subject_key_ids` of the affected person carry revocation rights per CC 2.4.1.1 rule 2) |
| **Mass casualty incident coordination** | Authority emits `event_listing` for the incident; first responders join via `community` with `cohort_subkind: professional` (not yet codified) OR ad-hoc `cohort_subkind: custom:incident_response_X`; coordination uses `chat_message` scoped to the responder cohort; resource requests use the mutual-aid composition pattern above |
| **Infrastructure failure notice** (boil-water / power outage / gas leak) | `news_article` from utility authority with `cohort_scope: community` scoped to affected geographic cells; `event:lifecycle:{state}` for advisory progression; FOIA-shape `consent_record` later for post-incident reports |
| **Disaster recovery / mutual aid activation** | Federation of geographic communities; time-bound activation rides `event_listing` lifecycle states |
| **CONSTITUTIONAL-level federation halt** | Per [CC 4.2.1](part_4_composition_governance.md#4.2.1) `EmergencyShutdown CONSTITUTIONAL` + `accord:invoke:notify:{notify_id}` / `accord:invoke:drill:{drill_id}`. The accord's holders are those of its bundle in force, and a strict majority of them decides ([CC 4.2.6](part_4_composition_governance.md#4.2.6)); the halt fires on one holder's row ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)); the accord's roster-keyed halt rides existing primitives + scope-isolation rules. Distinct from operator-level emergency messaging (which is geographic-scoped + authority-emitted) — accord invocation is federation-wide-halt-level, not local-incident-level |

**No new structural primitives are needed for emergency messaging either.** The authority profile (who can emit emergency advisories) composes via `identity_occurrence` cross-attestation from licensed authorities + the geographic community's roster/admission gate (`partner_role: emergency_authority` is the typed authority dimension). The priority profile (urgency / immediacy) composes via the existing `oversight_mode` envelope field + per-cohort `consensus_protocol` (many emergency emitters bypass per-message consensus per their pre-cross-attested authority status — same shape as substrate-self-report `system:*` reservations from [CC 3.4.3](part_3_the_namespace.md#3.4.3)). The geographic propagation (cascade-by-containment) composes via [CC 2.6.6.2](part_2_the_grammar.md#2.6.6.2) containment semantics.

**The compositional reach is the point**: civic participation AND emergency messaging require no new structural primitives at any layer. Geographic communities + location_proof admission + opt-in privacy disclosure compose with consent / DSAR / partnership ceremonies + identity / family + content sub_kinds and event_listing into the full civic-engagement surface.

The 1+4 lockdown holds across this entire surface: the wire format is rich enough for democratic-participation use cases without expanding the structural set.

##### Canonical `cohort_subkind: infrastructure`

The second codified community subkind: a **governed room of canonical or bootstrap service installs**. It is no root. It is the shape the CIRIS canonical services (Registry / Lens / Node) adopt instead of a `family` (for a public content model, a decentralization ramp and legitimacy). Where `geographic` answers "who is physically here," `infrastructure` answers "who is a recognized operator of this public service."

It differs from `geographic` in two load-bearing ways:

1. **No location gate.** Admission requires NO `location_proof` and NO `geographic_constraint`. The candidate is a *service install*, not a located person.
2. **Admission quorum is over FOUNDERS, not all members** — the anti-Sybil guardrail for an `infrastructure` community. In `geographic`, admission is evaluated per `consensus_protocol` over the *current member set*. That is correct for a city (members govern themselves) and **wrong for a room of service installs** (flood the membership → dilute the quorum → admit rogue "canonical" operators). `infrastructure` therefore pins admission to the founding core.

The `cohort_subkind_payload` for `infrastructure`:

```
infrastructure_constraint {
  service_class: string // open vocab; e.g. "registry" | "lens" | "node"
    // | umbrella "canonical"
  admission_quorum_basis: "founders" // REQUIRED literal "founders" — the set of members
    // with role == founder. Admission/removal of any
    // member is evaluated by consensus_protocol over
    // THIS set, never over all members. (Contrast:
    // geographic evaluates over the current member set.)
}
```

**Conformance requirements for an `infrastructure` community:**

- `consensus_protocol` MUST be a `quorum:M/N` kind ([CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6)); `founder_only` / `unanimous` / bare `majority` are NON-conformant for `infrastructure` (a single founder must not be able to admit unilaterally; a growable core must not require all-N). `founder_only` is a protocol for a family, a publication's subscriber list and a room's own listing ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). Any other community above the family that names it is refused, and an affiliation names it only under the one-voice countersign rule ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)).
- `consensus_protocol_entrenched` MUST be `true` — the admission door cannot be lowered after founding. A `supersedes` that would weaken `consensus_protocol` or change `admission_quorum_basis` away from `founders` is a `hard_case:community_consensus_protocol_violation` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)) and concludes nothing.
- `M/N` is the absolute-`M` reading per [CC 4.4.3.18](part_4_composition_governance.md#4.4.3.18), evaluated over the **founder** subset (`role == founder`), independent of how many non-founder members exist. `N` is the founder count and `M` is its strict majority, ⌊N/2⌋+1, as for the accord ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). A record naming any other `M`, such as `quorum:2/5` or `quorum:3/3`, is refused at founding and at a `supersedes`, with `federation_community_consensus_protocol_violation`.
- `M ≥ 2`, and the founder set MUST be founded at **N ≥ M + 1** active human founders; a charter or admission floor that raises the effective `M` MUST be refused rather than applied silently. The liveness margin, the declared stalled state and the one bounded recovery row are T7 below. A resignation that leaves exactly `M` founders stalls the room, loudly and by design. Recovery is the conferring body's naming of an added founder seat, never a lowering of `M`.
- Content is Commons-tier: plaintext, holding claims at federation scope ([CC 3.1.3.3](#3.1.3.3)); NO at-rest DEK cascade; [CC 5.2](part_5_transport_substrate.md#5.2) structural-invisibility does NOT apply (canonical-service trust data is public by design).

**Membership change ceremony**: same roster-version shape as `geographic`, but the admission predicate is `consensus_protocol` over the founder subset — there is no `location_proof` containment check. Adding a fourth+ operator (e.g., a new independent Node operator) is a founder-quorum event; the new member joins with `role: member` (non-founder) and does NOT thereby gain admission authority. Promoting a member to `role: founder` (widening the admission quorum basis) is itself a founder-quorum `supersedes`. The door widens by the existing door's consent or, while the roster is stalled, by the one bounded recovery widening T7 admits on the strength of a row counted over the bundle's holders.

**Infrastructure does not vote (normative).** A founder of an `infrastructure` community is a **human-held key** whose `identity_type` ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) does not include `node`. It is either (a) a key that includes `user` and is named by a row counted over the bundle's holders (T2 below), or (b) a **current holder of the accord family**, who qualifies directly, with no self-conferred role. Such a holder is `accord_holder`, human-held by the definition of the holder triple ([CC 4.2.3](part_4_composition_governance.md#4.2.3)). A holder's eligibility is judged on the accord roster fold at the instant, so a key that leaves the accord roster leaves the active founder set (T7). A key whose `identity_type` includes `node` — a canonical install, a relay, any service occurrence — MUST NOT carry `role: founder` and MUST NOT be counted in the community's `consensus_protocol`. It joins as `role: member`, and its standing is *serve, store, replicate*. A substrate MUST NOT count as a founder a `node`-bearing key that a `community` row or `supersedes` lists as one, and reports `hard_case:community_consensus_protocol_violation` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)). A consumer's roster fold MUST drop such a seat rather than count it. The reasons are [CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1) (`node` is "steward + `infra:*` reach only, never agency") and the threat the split closes. Three installs with votes are three HSMs with the same compromise surface as one. A compromised install that holds no vote can serve stale or missing records, which a Transparency Service's Receipts detect, but cannot mint a licence, a key record or a roster change that verifies. What the regions distribute is *serving*, not *authority*. A room named `ciris-canonical` is founded after the genesis by a birth row its founders sign. **Its founders are the accord's three holders `A1`, `B1` and `C1` themselves** (the admission quorum *is* the accord's), and a canonical install joins as a member. The same three keys therefore act on two planes that stay distinct: as the accord they decide by later genesis bundles under [CC 4.2.6](part_4_composition_governance.md#4.2.6) and hold the halt; as the community's founders they sign community rows under `quorum:2/3`. All three sign once, at the room's founding (the founding rule of [CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2)); every later change — adding or removing a member or a node — is 2-of-3, and nothing requires all three again.

**Worked example: a room named `ciris-canonical`, as its birth row and a first widening would list it**:

```
community {
  community_key_id: <the id derived from its founding>, // CC 3.3.4; "ciris-canonical" is no id
  community_name: "CIRIS Canonical Services",
  cohort_subkind: "infrastructure",
  cohort_subkind_payload: {
    infrastructure_constraint: {
      service_class: "canonical", // umbrella: registry + lens + node
      admission_quorum_basis: "founders"
    }
  },
  members: [
    // founders: the three holders the genesis bundle names — human-held accord_holder
    // keys, founders directly. Each signs the birth row once, after the genesis;
    // every later change is 2-of-3. Not the installs' keys. Each entry also
    // carries joined_at, POSIX milliseconds (CC 2.6.1.4), left out here.
    {key_id: "A1", role: founder},
    {key_id: "B1", role: founder},
    {key_id: "C1", role: founder},
    // members: a canonical install (a claimed node key), seated by the founders'
    // quorum (2-of-3) with no acceptance — a node has no agency — and, over time,
    // Lens/Node installs + independent operators. A member serves, stores and
    // replicates; it casts no vote:
    {key_id: "<the key id of the serve node canonical-1>", role: member},
    // a further install joins by a 2-of-3 widening
  ],
  consensus_protocol: "quorum:2/3", // over the 3 founders — the accord holders
  consensus_protocol_entrenched: true
}
```

A consumer reads the room by its `community_key_id`, the id derived from its founding ([CC 3.3.4](#3.3.4)), and resolves the live member set via `resolve_community` ([CC 4.4.3.7](part_4_composition_governance.md#4.4.3.7), [CC 2.7.1](part_2_the_grammar.md#2.7.1)). It does NOT hard-pin per-install fingerprints. The Reticulum addressing dual: `community_key_id` is a CEG-directory binding (not a Reticulum destination) — resolve → path-request two of the three founders → verify the quorum attestation; reachability is never an attestation ([CC 5.3.3.9](part_5_transport_substrate.md#5.3.3.9) / [CC 3.4.4](part_3_the_namespace.md#3.4.4)).

**Default trust, not forced root.** The shipped default root is the humanity accord's bundle (T5 below). It is **NOT a forced root**. A conformant consumer MUST be able to **re-root**: un-trust the default, accept another bundle instead or in addition, or run with none ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). Whoever wants a root of their own mints a bundle by the same ceremony ([CC 4.2.1](part_4_composition_governance.md#4.2.1)). The accord's bundle carries no privileged wire status, only a shipped default. `ciris-canonical` names a room whose founders are that bundle's holders. It is no root and no part of the pin, and it confers nothing on a node that has not accepted the bundle. `infrastructure` is a **general primitive**: any operator MAY found such a room for the installs of a service. Membership grows by the community's own `consensus_protocol` (founder-quorum vote, above), never by fiat. A forced root is a walled garden; a default-plus-re-root is a federation — this is the autonomy/justice seam: unregulated standing without the steward's permission. *(All resolution is `key_id` → signed `transport_destination` → Reticulum, [CC 4.4.3.8](part_4_composition_governance.md#4.4.3.8); DNS is never part of the trust or addressing chain — a deployment's HTTPS hostname, if any, is operational convenience outside this spec.)*

**Trust ≠ membership.** Accepting a bundle is **trust, not membership** ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). Membership of `ciris-canonical` is a separate standing. A consumer or substrate MUST NOT conflate the two:
- **Trust + serve** (no membership): a node whose owner has accepted a bundle **serves** under it (relays, stores, transports, serves reads) **without being a member** of any room. It holds no community DEK (an `infrastructure` community has none, being Commons-plaintext, [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4)) and does **not** count in any room's `consensus_protocol` ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). Trust is the shipped default (above); serving follows from trust.
- **Membership** is standing *in* the group: sharing its DEK where one exists, standing to speak AS the group, and counting in `consensus_protocol` **only where the member's role is one the protocol counts**. That is every member for `geographic`, founders alone for `infrastructure`, and never a `node`-bearing key, per the paragraph above. It requires **admission by that community's own protocol** (founder-quorum for `infrastructure`, [CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6)). The founders of a room named `ciris-canonical` are the accord's three holders; a canonical install joins it as a `role: member` — standing without a vote. A generic node shipped with the default anchor only **trusts + serves** under the bundle.

The worked-example member list above is the *founder/member* set of the room. The nodes that ship with the default anchor are the *trust* set of the bundle. They are different populations, and the shipped default gives trust in the bundle, never membership of the room.

##### Who owns a key (normative)

A device cannot accept anything for itself, and neither can an `agent`-role identity. So every `node` key and every `agent` key is held by one person who answers for it: its **owner**, also called its **steward**. The owner says so in one signed row, the **owner-binding**. A key whose live owner-bindings name exactly one owner is **steward-bound**. This entry is the whole rule for that row.

| Question | Answer |
|---|---|
| What the row is | a `delegates_to(owner → K)` carrying `delegation_purpose: "owner_binding"` ([CC 2.4.1.2](part_2_the_grammar.md#2.4.1.2)); no new primitive |
| Which keys need one | every key whose `identity_type` ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) includes `node` or `agent` |
| Who signs it | the owner: `attesting_key_id` is the owner's key, and the signature is the claim of ownership ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Any live key of the owner's roster signs as the owner ([CC 3.3.6.4](#3.3.6.4)) |
| Who may be an owner | an adult ([CC 3.4.13](#3.4.13) Q1): a `federation_keys` identity with `user` in its `identity_type` that is not itself steward-bound. An owner MUST be an adult, and a minor's nodes are owned by a guardian. A binding whose owner a row on record places in a minor band counts for nothing. An owner with no band on record counts, as the fail-secure rule of [CC 3.4.13](#3.4.13) lets them announce |
| How many | at most one live owner on a key at any time; the owner's re-signed rows at wider scopes are bindings by that one owner |
| Where it sits | the scope its owner first places the node at, `self` or `federation`; the owner may re-sign it at another scope |
| How long it lasts | it SHOULD carry `delegation_valid_until` ([CC 2.4.1.2](part_2_the_grammar.md#2.4.1.2)), so it can lapse ([CC 2.7.5](part_2_the_grammar.md#2.7.5)) |

**Three readings of the row.** Every rule that asks about ownership asks one of these, and nothing else answers them.

| Reading | Value |
|---|---|
| `owner_of(K)` | the owner named by the live owner-bindings of `K`. It resolves to at most one key, never to a set to be reduced |
| `is_steward_bound(K)` | for a `node` or `agent` key, true iff the live owner-bindings on `K` name exactly one owner, an adult `user`-role identity that is not itself steward-bound. For a minor's `user` key, true iff at least one guardian's binding on `K` is live |
| `accountable_root(K)` | true iff `K` is a `user`-role key of an adult ([CC 3.3.12](part_3_the_namespace.md#3.3.12) I1 band) not itself steward-bound, or `is_steward_bound(K)` |

Nothing else binds a key: not an `identity_occurrence` ([CC 3.3.6](#3.3.6)), which places a key under an identity and binds nothing by itself; not a `delegates_to` of any other purpose; not `K` being a `user` key itself. A steward-bound key ends at an accountable human. A `node` or `agent` key with no owner-binding, or with live owner-bindings naming more than one owner, is steward-less. An accountable adult ends every ownership chain and is the accountable root of what they found or appoint. The [CC 4.5.5](part_4_composition_governance.md#4.5.5) clause-(b) check, and its moderator-appointment and delegation predicates, name these readings.

**One owner at a time: the single-owner invariant (MUST).** Steward-binding answers "is this key accountable to a human?". Ownership answers "to which one?", and it has one answer. Ownership is read from the bindings a node holds, and no binding is refused and forgotten ([CC 2.7.3](part_2_the_grammar.md#2.7.3)). Only a binding the key's own signature cosigned counts (The first binding, below), so a stranger's binding is held and counts for nothing. Where the live counted bindings name one owner, that is the owner. Where they name more than one, the key has no owner until all but one are withdrawn. The incumbent signs a `withdraws` or a `recants` under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), or its binding lapses. Ownership therefore moves by withdraw-then-rebind or supersede-then-rebind, never by adding an owner. A second distinct claimant is never merged, as at a node's first-run claim. Two nodes that hold the same bindings read the same owner, in whatever order the bindings reached them. Only the owner-binding purpose is single-valued. Act-on-behalf and hierarchy delegations stay multi-parent ([CC 4.5.13](part_4_composition_governance.md#4.5.13)) and this rule does not gate them.

**How ownership is read (MUST).** Ownership MUST be resolved by `owner_of`, which reads owner-bindings and nothing else. A reader that returns every live `delegates_to(user → K)` whatever its purpose MUST NOT be used to resolve ownership. It would count act-on-behalf and hierarchy edges as owners.

| Live owners of `K` | What a reader does |
|---|---|
| none | `K` has no owner, is steward-less, and has an empty `self` cohort: its `self` content goes nowhere beyond the key itself |
| one | that key is the owner |
| two or more | the `self` boundary is undefined. `K` MUST NOT be treated as owned by any of them: a hard error, with no widening of `self` |

A consumer that widens `self` to a person's several devices through `owner_of` MUST treat any count other than one as an error and fail closed. It MUST NOT pick one owner from a sorted set. An adversary who landed a second binding whose `key_id` sorts first would then become the owner. The base resolution of [CC 5.2](part_5_transport_substrate.md#5.2), the occurrences of one `attesting_key_id`, is single-key and needs no such care.

**`self` is one owner's keys.** The `self` cohort is the set of nodes sharing one owner: a person's own devices, distinct keys joined by their owner-bindings. For `self` content an outsider is exactly a node not owner-bound to my owner ([CC 1.13.3.4](part_1_foundation.md#1.13.3.4), [CC 5.2](part_5_transport_substrate.md#5.2)). An `identity_occurrence` of an owned key inherits its key's owner. So the occurrence set of CC 5.2 is a subset of the owner's cohort. The owner-binding widens that set to the person's distinct device keys. It does not replace it, and the two never disagree on who is in.

**Where the row is placed.** The first owner-binding of a node is written at the scope its owner first places the node at: `self` for a private device, and `federation` for an announced seat. The owner MAY later re-sign it at `federation`, which is announcing the node ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). When an unannounced node joins a group, the owner re-signs the binding at that group's scope, so the group's members can see who owns the node. A row placed at `family` names the family in `family_id`, and a row placed at `community` or `affiliations` names the group in `community_id` ([CC 2.1](part_2_the_grammar.md#2.1)). The owner alone signs the placed row, and the group's count has no part in it. That scope is `family`, `community`, `affiliations`, or a wider cohort the owner belongs to. The re-signed row is a second owner-signed row beside the first one, never a replacement, and the audience rule of its tier places it. Every one of the seven scopes is an admissible audience for an owner-binding, with one exception. A node that carries the occurrence of a `user` key a row on record places in a minor band never carries one at `federation`, whoever owns it. Its node does not sign one, and a node that receives one keeps it and does not serve it at `federation` ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). A person with no age assurance on record is not placed in a minor band ([CC 3.4.13](#3.4.13)). `owner_of` folds every live binding of the key, so ownership never depends on announcement or on any re-signing. An announcement at `federation` makes the group-scoped rows redundant in reach and leaves them standing.

**The owner of a room key.** In a private room ([CC 3.1.3.2](#3.1.3.2)) a node's or an agent's room key takes its owner-binding as a row of that room. The owner signs it under the owner's room key and the key owned cosigns it. It names no identity, and any holder of the room's rows can check it, member or not, since it is a row and not the binding of a voice. It is never written at `self` under an identity key and is never re-signed outside the room. The three readings above are then read inside the room, from rows under room keys. The steward-binding gate below reads that row for a room key.

**The first binding (MUST).** An owner's signature alone does not prove authority over the node. So an owner-binding counts toward ownership only when the node's own key cosigned it, or the node's genesis record carries it ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The first is set at provisioning, and a binding after a handover is cosigned the same way. Provisioning custody decides it, never who reaches a node first and never a `key_id` sort. A node with no first owner is unowned, with an empty `self`. It is not open to the first claimant: a remote party cannot sign a binding onto an unclaimed node's `key_id` ahead of its owner. A person's next device takes its first binding by **Adding a device**, below.

**What the binding opens: the steward-binding gate.** A `node` or `agent` key MUST be steward-bound before it is admitted to any community that is not `infrastructure`: a `family`, a `community` or an organisation. An `agent` key MUST be steward-bound before it is admitted to an `infrastructure` community too. The one exemption is a `node` member of an `infrastructure` community, which has no agency and is never asked ([CC 3.1.3.2](#3.1.3.2)); its owner is tested at its `serve` seat ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). A widening does not seat an `agent`-role member that lacks a live owner-binding in any community, nor a `node`-role member that lacks one outside `infrastructure`; it concludes nothing for that member. With no owner, a key MAY trust and serve `infrastructure` communities and does nothing more. Such a key lives to its own record's end and renews itself there ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). Once it stops renewing, its rows lapse unless a live row names them. It holds no `serve` seat, which needs an owner who has announced the node ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). Membership outside `infrastructure` is an authority act, standing to speak in the group. Authority MUST root in an accountable human, never in a bare node ([CC 1.13.2](part_1_foundation.md#1.13.2), [CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)). The ground of the gate is custody, not substrate; `identity_type` is how the wire reads that fact. The binding is a precondition and not the vote. The admitting community's `consensus_protocol` still decides whether the owned key is admitted.

**Conferral is not stewardship.** Stewardship is a custody relation over a key that cannot accept for itself. A capability conferral is a grant the receiving side must accept by a row that names that grant ([CC 3.1.2.1](#3.1.2.1)): a person for themselves and for the keys they own. The T3 edge below roots the owner's nodes in a root, and it accepts no grant. No ceremony substitutes for that acceptance. An act the receiving side must accept cannot be custody of the target. So `is_steward_bound`, its admission gate and the `steward_bindings_of` fold read owner-bindings alone. They never read conferrals, occurrences or any other edge. Four consequences follow, paired so the gate and the fold never disagree.

- A quorum MAY confer a duty scope ([CC 4.5.5](part_4_composition_governance.md#4.5.5) `moderate` / `takedown` / `review` / `slash`) or any delegation-plane capability on an adult `user`-role key, and the write gate MUST NOT refuse it as a stewardship act ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).
- Steward-binding an adult remains forbidden, except under adjudicated incapacity ([CC 3.4.12](part_3_the_namespace.md#3.4.12), the presumption of capacity).
- Registering a person as `agent` or `accord_holder` to route a duty past the gate is a misclassification, and this rule makes it unnecessary.
- The steward gate is not an age gate for conferrals. A duty scope that needs an age or assurance floor MUST declare it on its own [CC 4.5.5](part_4_composition_governance.md#4.5.5) row, per the [CC 3.4.11](part_3_the_namespace.md#3.4.11) ladders, and never inherits it from a custody rule.

The same reading, and nothing else, is reused where a person cannot accept for themselves: an adult under adjudicated incapacity ([CC 3.4.12](part_3_the_namespace.md#3.4.12)) and a minor under guardianship ([CC 3.4.13](part_3_the_namespace.md#3.4.13)). The relations are not alike, and this document draws no analogy between an agent and a child ([CC 1.13.2](part_1_foundation.md#1.13.2)).

**A key held for an organisation.** Where a steward holds a `node` or `agent` key on behalf of an organisation, the owner-binding names the organisation's affiliation in `on_behalf_of`. The row names that affiliation's roster version in `refs.head`. It is cosigned under that affiliation's protocol ([CC 2.4](part_2_the_grammar.md#2.4)), the same shape as a licence under [CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3): each voice is a further statement over the same payload, counted at that head. A binding whose `on_behalf_of` names a group that is no affiliation is refused `owner_binding_not_an_affiliation`. The affiliation answers alongside the steward once its count is met, and until then the binding binds the steward alone. `slash` and `quarantine` ([CC 3.1.9.2](#3.1.9.2)) then reach the affiliation's keys as well as the steward's, and the record names the deploying organisation first. A steward who is the organisation's employee signs as the accountable human the gate requires. The organisation does not escape by naming one. Without `on_behalf_of` the binding is a personal steward's. The `community_id` of a binding places the row and names no organisation ([CC 2.1](part_2_the_grammar.md#2.1)).

**The recovery path: an owner who is gone, or one who should not be there (MUST).** No key is locked ownerless forever. Being ownerless is fail-secure, with no `self`-scope delivery, and it is never permanent. A live owner-binding is taken away from outside the owner's hand on one of two findings, each made by a Wise-Authority quorum ([CC 4.3](part_4_composition_governance.md#4.3)).

| Finding | What it finds |
|---|---|
| abandonment | the owner is provably gone: an owner key lost and unable to sign a `withdraws`, shown by sustained non-response and out-of-band confirmation |
| seizure | a live wrongful owner-binding, admitted by front-run or fraud |

A front-run that installs a live adversarial owner is therefore reversible. A partition merge that admits two owners is repaired to one by the same authority. A binding that is merely quiet is not withdrawn as dead: the liveness predicate is pinned per deployment.

*Who signs the withdrawal.* [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) admits no stranger's `withdraws` against a live binding, and recovery adds no primitive. The owner-binding names `K` in its `subject_key_ids`, so `K` itself may sign under rule 2. A recovery authority `R` holding `delegates_to(K → R, scope: [owner_binding_recovery])` may sign under rule 4. The key that is still being kept running is the subject with standing to say its owner is gone.

*The recovery gate.* A rule-2 or rule-4 `withdraws` against a live owner-binding concludes nothing unless it carries a `wa_adjudication_ref`. The reference names a quorum finding of abandonment or seizure against that binding. Without this gate a compromised node key withdraws its own owner, and the single-owner invariant is worth nothing. The node records the finding; it never makes it. In the form of edition 2 the reference stands in `refs.also` under the role `cites`, beside the withdrawn binding under `target` ([CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)).

*What abandonment rests on.* The measure is a signed freshness floor: the `asserted_at` of the owner's most recent owner-signed row that the node holds, a fold the node computes and no row of its own. The owner-binding itself sets the first floor, so no binding is floorless. Abandonment needs that floor to have stood still for longer than the deployment's `owner_abandonment_window`, and the out-of-band confirmation above. The window's floor is **90 days**. A deployment MUST publish its window; where none is published, no abandonment finding is admissible.

*The four steps.* They MUST NOT be collapsed.

1. A petition, `wa_adjudication:petition:v1` under the petitioner's key, naming `K` and the evidence.
2. The quorum finding, minted as the attestation the `wa_adjudication_ref` resolves to.
3. The gated `withdraws`, after which `K` is unowned: an empty `self` cohort and no `self`-scope delivery.
4. A fresh owner-binding under the first-binding rule above, cosigned by `K`.

Reclaim MUST NOT move a key from incumbent to claimant in one act. Passing through the unowned state is what keeps the single-owner invariant, and keeps an unclaimed node closed to the first claimant.

**Adding a device.** The genesis binding of a person's *next* node is set by the owner's own pen on a node they already own, while the self's roster holds one key. With two or more keys a new `user`-role key lands by the self-roster door ([CC 3.3.6.4](#3.3.6.4)). That door is a strict majority of the live roster, the proposer included, or the lone path after its window unless a strict majority of the other members objects. Either way it is peer to peer, with no canonical store. **(a)** On the pairing plane an unowned node may originate exactly one kind of message: a **device-join request**. Its own key record and its own route are possession rows, public like any unowned node's ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)), and this rule does not reach them. It is an opaque request of kind `0x0000_0002` that carries exactly two fields, `key_record` (the sender's own key record, self-signed: scrub key, `key_id` and signing key are one key) and `challenge` (32 fresh random bytes, present exactly when `key_record` is). It is signed by its node key, with the public halves of its occurrence keys in the record, and carries no attestation, no route and no third party's record. The receiver checks, in this order and before any cryptography: a per-sender-key rate, a per-link rate, then a node-wide ceiling on pending requests; only then does it verify the record and the signature. A known key takes the ordinary path and its record is ignored; an unknown key without a record is dropped; it serves and asserts nothing else until bound. The request moves no trust state and confers nothing, so T8 (i) is untouched, and the receiving node holds it only while its owner has opened "add a device" for a bounded window. **(b)** The owner's one approval signs **two rows, each standing alone**: the owner-binding `delegates_to(owner → new node, infra:*)` of this section and the new node's device occurrence under the owner's self ([CC 3.3.6](#3.3.6)). The binding is admitted first and the occurrence second, and the new node applies the binding through its own setup door before it links. **(c)** The availability residual is accepted and bounded. The receiving node holds at most a fixed number of pending join requests and one per sender key. So a flooder who refills free keys can keep the receiving node's ceiling full and delay a join. That is availability, not safety, and is met by the owner-opened window, fair eviction and the joiner's retry. It is never met by a proof-of-work stamp, which would price joining against the preamble's precondition that joining costs nothing. **(d)** The **matching code** the owner compares MUST be derived by the owner's own node from the request (requester key and challenge) and MUST NOT be supplied by the requester; the derivation is the implementer's. The request's signature, and any proof of the join a host signs, is under a signature suite in force ([CC 2.6.1.13](part_2_the_grammar.md#2.6.1.13)); its preimage stays the implementer's. **(e) Under the per-link hybrid seal ([CC 5.3.3.10](part_5_transport_substrate.md#5.3.3.10) E1), the joining device is unowned but never anonymous.** The seal admits an initiator with no owner-binding on the pairing plane only, and binds the initiator's **self-signed node key** into the handshake. The key that opened the sealed link, the key that signed the device-join request and the key the matching code is derived from MUST be one key. The responder is the owner's announced node authenticated by its published transit pair, and a link opened this way carries the pairing plane and nothing else. Proof of possession verifies the key's `key_id` fingerprint against its public key ([CC 2.6.8](part_2_the_grammar.md#2.6.8)), so a self-signed record cannot claim another key's id. Together these close on-path substitution. What the person types into the new device and the device's fresh keys cross under post-quantum confidentiality. The device they approve is provably the device that asked, the first device still tells a stranger nothing before approval, and nobody can dial an unowned node. A fresh device roots the canonical nodes' transit pairs from the genesis bundle ([CC 5.3.4](part_5_transport_substrate.md#5.3.4), the seat bindings the bundle names), seals to one, and replicates the owner node's announced binding before it dials the owner node. **(f) Offline or LAN-only pairing:** where no canonical node is reachable, the owner's device-join pairing payload (the [CC 2.6.8](part_2_the_grammar.md#2.6.8) contact code or its QR form) carries the owner node's transit pair. The new device pins it **for that one pairing link only**, never stores it as Rooted, and every key-bound rule of (e) applies unchanged.

##### Stewardship by kind of key, and the guardianship of a minor

The minor-guardianship relation below is a **user-target** binding under the same discipline: each guardian's binding is transferred by `supersedes`, never accreted. A minor may have more than one guardian, each by a binding of their own ([CC 3.4.13](#3.4.13) Q7).

**Minor stewardship — the structural no-slavery guarantee.** Steward-binding is **responsibility, not property**: a steward is responsible *for* a ward, never a holder *of* one. The federation's value is fixed — *"Stewardship: Treat autonomy and ethical agency as a trust"* ([CC 1.14.6](part_1_foundation.md#1.14.6)) — and the wire format MUST hold it **by construction**. There are exactly three subjects of stewardship, and a fourth that is **un-stewardable**:

- **`node`** (infrastructure) — steward + `infra:*` reach only, **never agency**; admitted under the steward-binding gate above ([CC 3.2](part_3_the_namespace.md#3.2)) **unchanged**.
- **`agent`** (a key with a brain) — partnership and agency *under* stewardship, held by an accountable human who answers for it ([CC 1.13.2](part_1_foundation.md#1.13.2)); admitted under the steward-binding gate above **unchanged**.
- **`user`-as-minor** (a child) — a guardian holds the minor's binding, per the guardianship rule below. The row and the gate are the same as for a node or an agent: a `user → key` steward-binding that `is_steward_bound` folds. `is_steward_bound` reads a minor's guardian bindings as a set, so one live guardian binding binds the minor ([CC 3.4.13](#3.4.13) Q7). The duty it carries is the guardian's under their own law ([CC 3.4.13](part_3_the_namespace.md#3.4.13)), not an operator's.
- **`user`-as-adult** — **self-sovereign and un-stewardable**: no steward-binding whose target is a self-sovereign adult is admissible except under the adjudicated-incapacity basis of [CC 3.4.12](part_3_the_namespace.md#3.4.12). You never steward a node, an agent, or a person as a possession. You are responsible *for* a node or an agent you root. An adult answers only for themselves.

**Guardianship rule (normative).** An under-18 `user` identity **MUST** have a **live steward-binding** — a non-superseded, non-withdrawn `delegates_to(adult-user → minor-user)` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)) — from an adult (18 or older) `user` identity at all times. **No `user` identity that a row on record places in a minor band operates without a live adult steward.** A person with no band on record is governed by the fail-secure rule of [CC 3.4.13](#3.4.13). The adult is the `attesting_key_id` of the `delegates_to`; **its signature on that envelope IS the agreement-to-stewardship** — the explicit act by which the guardian consents to be the accountable responsible party for the minor ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Guardianship is **transferable and revocable** through the existing structural composers, with **no new primitive**. A new guardian's `delegates_to` carried as a `supersedes` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) replaces the prior binding only where the current steward has signed its own step-down or a court's order names the new guardian. A new guardian's signature alone displaces no one. A court's order is attested by people it binds, under their own keys; which of them admit it turns on the minor's band (the table below). No one else's word for a court is admitted, and the named guardian's attestation does not count alone; a `withdraws` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) by the current steward (or by a subject with revocation authority over the binding) ends it. A minor whose steward-binding goes non-live (superseded-without-replacement or withdrawn) is **steward-less and MUST NOT operate** until re-stewarded — fail-secure, identical in posture to a steward-less `node`/`agent`.

**A contested guardianship (normative).** A guardianship is contested while a node holds an attestation of a court's order by a person the order binds, the order is not yet admitted, and the current guardian has not stepped down. A node decides no custody. It keeps the dispute from harming the minor and tells those who can act.

- **The minor is heard at any age.** A minor's own attestation opens a contest, whatever band is on record and where none is.
- **The minor is not cut off.** While the contest stands the minor keeps operating under the floor of [CC 3.4.13](#3.4.13). The current binding stays live, so the rule against operating without a guardian does not fire.
- **Powers freeze.** While the contest stands no new act of either guardian over the minor is admitted: no new delegation, no new grant of the minor's content to a guardian, no change to a group the minor is in.
- **Someone is told.** Opening a contest raises the safeguarding report of [CC 3.4.13](#3.4.13) to the mandated-report endpoint.
- **A contest ends** when the current guardian steps down, when the order is admitted, or when every attestation that opened it is withdrawn.

Whose attestations admit the order turns on the minor's band ([CC 3.4.11](#3.4.11)), and the guardian the order names always attests with another.

| Band on record | The order is admitted on |
|---|---|
| `under_13`, or none | the named guardian and the guardian it displaces. The minor's word opens the contest and does not count toward the order |
| `13_15` | the named guardian and either the minor or the guardian it displaces |
| `16_17` | the named guardian and the minor; or the named guardian and the guardian it displaces, unless the minor has attested a refusal |

A node estimates no age: where no band is on record the minor is treated as the youngest. A child's word may be pressed from them by either adult, so it never admits an order alone. A young child whose guardian will not step down waits on the court's own power to compel it; no rule of this document reaches further, and each community decides whom it recognises meanwhile.

**Why these bands (informative).** A child capable of forming views is heard in every matter affecting them, with weight according to age and maturity (Convention on the Rights of the Child, Articles 5 and 12; General Comment No. 12, CRC/C/GC/12, 2009). Best interests come first, and protection from abuse is owed (Articles 3 and 19). Only a competent authority separates a child from a parent (Article 9). The Hague Convention on the Civil Aspects of International Child Abduction (1980) sets no age for a child's objection, weighs it by age and maturity (Article 13), and ceases to apply at 16 (Article 4). Fourteen-year-olds did not differ from adults in understanding and reasoning about treatment decisions, and nine-year-olds did (Weithorn and Campbell, *Child Development* 53, 1982). English law presumes capacity to consent to treatment from 16 (Family Law Reform Act 1969, section 8) and judges it case by case below that (*Gillick v West Norfolk and Wisbech AHA* [1986] AC 112). The line at 13 follows the band this document already keeps.

**User-target admission rule.** The steward-binding gate above guards only the `node`/`agent` direction; without this rule a `delegates_to` whose target resolves to a `user` would be unguarded, and stewarding a person admissible. A substrate evaluating a `delegates_to(S → T)` whose **target `T` resolves to a `user`-role identity** ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) counts it **only if** all of the following hold; otherwise it concludes nothing:

```
admit_user_steward_binding(delegates_to S -> T):
  require  delegation_purpose == owner_binding // else not a steward-binding: ordinary admission, but never a duty onto a minor (below)
  require  user in T.identity_type            // target is a user identity
  require  age_band(T) == minor   (< 18)      // ward is a minor   — I1 age band,
                                              //   age_self_declared / age_assurance:* [CC 3.3.12]
  require  user in S.identity_type            // steward is a user identity
  require  age_band(S) == adult   (>= 18)     // steward is an adult at age_assurance:provider or above [CC 3.4.13 Q3]
  require  S == delegates_to.attesting_key_id // steward signed it = agreement-to-stewardship
  otherwise CONCLUDE NOTHING                  // the legs read other rows (CC 2.7.3)
```

The age band is the I1 band ([CC 3.3.12](part_3_the_namespace.md#3.3.12); `minor` < 18 / `adult` ≥ 18). The ward's `minor` band may rest on `age_self_declared`. The steward's `adult` band MUST rest on `age_assurance:provider:adult` or higher, and the guardianship relationship to that child MUST be verified ([CC 3.4.13](#3.4.13) Q3). A user-target binding where `T` is an adult **concludes nothing except under the adjudicated-incapacity basis of [CC 3.4.12](part_3_the_namespace.md#3.4.12)** — the un-stewardable case above, with its one aperture. A user-target binding where `S` is a minor, or where the agreeing signer is not the steward, concludes nothing. **A minor is a ward, never a duty holder.** A `delegates_to` whose target resolves to a `user` with the `minor` band, on any basis including `age_self_declared`, is the guardianship of this rule or nothing. Whatever its `delegation_purpose`, it confers no duty (`moderate`, `slash`, `takedown`, `review`, or one a community's record declares in `policy.duties`, [CC 4.5.4](part_4_composition_governance.md#4.5.4)) and never makes its target a named moderator ([CC 4.5.4](part_4_composition_governance.md#4.5.4)). Such an appointment is **void**. A duty-scoped `delegates_to` `D` onto `T` is void when both of the following hold:
1. a `minor`-band age row about `T` is held, assured or `age_self_declared`, live or retracted;
2. no assured `adult` age row about `T` (the `age_assurance:*` rung, [CC 3.3.12](#3.3.12)) is dated before `D`'s `asserted_at`.

A void edge concludes nothing (`minor_appointment_void`, a fold reason, [CC 2.7.3](part_2_the_grammar.md#2.7.3)) and never seats. A later adult proof does not revive it. The person, once proven adult, needs a fresh appointment and their own fresh acceptance. The rule is a fold over the held rows, so every node reaches the same answer in any order of arrival. Backdating `D` can only void it, a retracted minor row still counts, and a self-declared `adult` lifts nothing. A user with no age row takes ordinary `delegates_to` admission. A duty-free guardianship is unaffected. `node`/`agent`-target admission is governed solely by the steward-binding gate above and is **not affected** by this rule.

##### Trust and consent, by role

**Trust and consent are distinct, role-scoped relationships.** **Trust is inbound** — accepting what a member *produces*; **consent is outbound** — letting one's own data *flow to* a member ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). They are independent per role:
- **lens (observation):** *trust* = consume its `detection:*` scores; *consent* = your traces flow to it.
- **registry (authority):** *trust only* — there is no trace-flow to consent to; the founder-quorum is a **closed mutual-trust set** (the core trust each other).
- **node (consensus):** *trust* = accept its deferral / vote / moderation outcomes; *consent* is **medium-dependent** (moderation, routing, voting, …) but always expressed through the **one** `consent:*` object ([CC 3.3.1](#3.3.1) / [CC 3.3.5](#3.3.5)) — same primitive, many surfaces.

A consumer MAY hold any combination across role × axis (trust a member's output while refusing it data, or the reverse). There is no single "trust the community" switch ([CC 2.7.1](part_2_the_grammar.md#2.7.1)).

##### Canonical `cohort_subkind: public`

**The shape (normative).** A `public` community is a Commons-tier room with a roster. It is **founded by anyone** ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2): a founding record seats a listed member iff that member signed it; no owner gate). It is **moderated** exactly as every community ([CC 4.5.4](part_4_composition_governance.md#4.5.4): a named, steward-bound `moderate`-holder from creation, the election, fail-secure). It **admits by invitation** (below) and is **discoverable by a listing row** (below). Its crypto tier is the Commons: content at `cohort_scope: community` + `community_id` is **plaintext, no DEK**, the [CC 4.4.3.4](part_4_composition_governance.md#4.4.3.4) `infrastructure` carve-out generalised. A room whose content and roster anyone may read has no confidentiality claim against the public, so a DEK would be ceremony without a secret. Its audience is still the roster's claimed nodes under the audience rule ([CC 5.2](part_5_transport_substrate.md#5.2)) — *replicated on join, visible to everyone on request*. A non-member reads the listing and may read the content and the roster by asking a member's node, and nothing is pushed to a node whose owner has not joined. Anyone may view a public room's live stream, and only a member publishes one ([CC 5.1](part_5_transport_substrate.md#5.1)). A canonical holds the listing row and nothing else unless it joins. **The roster is public.** A non-member who reads a public room's rows can therefore tell who is in it, which no read of a private room's rows tells. What is said in a public room is cited, shared and proved outside it, and a reader proves a post only with the rows that seat its author. Joining a public room is therefore a public act, and a person who wants membership kept private uses a private room. The listing is the community's row, signed by a current `moderate`-holder ([CC 3.1.1](#3.1.1)); admission follows the room's `consensus_protocol` under the floor of [CC 4.5.13](part_4_composition_governance.md#4.5.13), by invitation, and no single vote admits. The room's record states its moderation rules from the grammar as it stands, and no new rule object is minted here. They are a published hash-pinned rule set ([CC 1.2](part_1_foundation.md#1.2) T1), a per-room watchlist ([CC 4.5.7](part_4_composition_governance.md#4.5.7), never global), `content_class` / `cw_class` / `content_rating` ([CC 3.3.12](part_3_the_namespace.md#3.3.12)), `legal_basis: CommunityStandards` takedowns with counter-notice ([CC 4.5.3](part_4_composition_governance.md#4.5.3)).

**Admission (normative).** A public room admits by the ordinary paths and no other: the room's declared `consensus_protocol`, or the invitation path of the governance policy table ([CC 4.5.13](part_4_composition_governance.md#4.5.13) `community_invite`). A member proposes, the invitee accepts, and the window runs. Reading a public room's content or roster seats nobody.

**What a public room holds (normative).** An item of a public room is a content row at `cohort_scope: community` with the room's `community_id`, authored by a member ([CC 3.3.13](#3.3.13)). A feed is a fold over the items of the rooms a reader reads ([CC 4.4.3.13](part_4_composition_governance.md#4.4.3.13)). A room for a dictionary, an encyclopedia or news is a public room whose items are of that kind, and nothing else. A dictionary is the worked instance. Its entry is an `encyclopedia_article` item for one headword in one language, and a revision of the entry `supersedes` it. Entries relate by `topical_relation:translation_of` across languages and by `topical_relation:disambiguates` between senses ([CC 3.3.11](#3.3.11)).

**The outside voice (normative).** A non-member answers an item of a public room by its own federation-scope row that names it: a `topical_relation:replies_to`, `comments_on` or `corrects` ([CC 3.3.11](#3.3.11)). That row holds no seat and is no item of the room. A reader is shown it only where its author is in the reader's trust set ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). A key enters a reader's view only through an edge of the reader's trust set or a seat in a room the reader reads. A flood of rows by other keys therefore shows a reader nothing, and costs a node no more than its receiver rates admit ([CC 5.3.3.10](part_5_transport_substrate.md#5.3.3.10)). Removing an edge removes all that reached through it.

**Discovery: the listing row (normative).** Discovery is a federation-scoped `scores` row by a `moderate`-holder on **`community:listing:v1`** ([CC 3.1.1](part_3_the_namespace.md#3.1.1)). It carries the name, description, `cohort_subkind`, the admission policy, the named moderator and the `community_key_id`. It is replicated like any Commons row. Each reader ranks it by the `regard:room` rows and labels of keys in its own trust set, and a row by a key outside that set counts for nothing for that reader ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34), [CC 1.13.3.3](part_1_foundation.md#1.13.3.3)). A node lists a room for a reader only where a key in that reader's trust set holds a positive `regard:room` row, placed at federation scope, on that room's listing ([CC 3.1.9.3](#3.1.9.3)). A member or any reader vouches for a room by such a row, and the row is the signer's own word. A listing no such row names is reached by its link or its `community_key_id`, and is never listed. A `regard:room` row names the listing row it is about by that row's id. A listing that supersedes it, such as a rename, is a new row that no earlier `regard:room` row names, and it is listed for nobody until a key in that reader's trust set signs one for it. Removing the reader's edge to a key removes the listings shown on that key's row ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). It is the community's own row and names no roster. A public room's roster is public and is read by asking a member's node; every other roster is never enumerable outside its cohort. An affiliation that is not public carries the same row, naming only its existence, its `community_key_id`, its officers' roles and its charter's licence classes ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)). There is otherwise no community directory in this document: a private community's `community_key_id` arrives out of band. A naming of a room by a trust root reaches only a reader whose trust set holds that root, and it unlists and bans nothing. A room's name is a label and never its id, which is its `community_key_id`.

**Publication is the seam (normative).** Posting into a `public` room is publication: the perceptual-hash tripwire of [CC 1.13.3.4](part_1_foundation.md#1.13.3.4) runs on the post exactly as it runs on a promotion into the Commons, never inside a private cohort and never on the device. It runs there because the post's audience is anyone who reads the room, and a room that anyone may read would otherwise be the way around the seam.

**Forbidding a room: no new power, and the reason recorded (normative).** CC admits no group ban, and this is where a reader will look for one. The accord's powers are enumerated and closed ([CC 4.2.1](part_4_composition_governance.md#4.2.1)): halt, notify, drill, resumption, root conferral, the pipeline grant, the amendment sign-off and entrenched ratification ([CC 4.5.1](part_4_composition_governance.md#4.5.1), [CC 4.5.1.2](part_4_composition_governance.md#4.5.1.2)). Its silence confers no authority, and it cannot reach the consent or licensure planes. [CC 4.5.3](part_4_composition_governance.md#4.5.3) reads the accord as the brake on category-wide exclusion, not its engine. What exists is what applies: a public room is moderated by its named holder, or fails secure without one ([CC 4.5.4](part_4_composition_governance.md#4.5.4)). Its duty holders' keys are subject to `slash` → `slashing:{outcome}` and the key-scoped `quarantine:{state}` marker ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)). A trust root may restrict what its own subscribers carry by `mesh_config` ([CC 4.2.1](part_4_composition_governance.md#4.2.1), relieve-never-expand), and every node's owner chooses what their nodes hold. Nothing bans a room mesh-wide, by construction.

##### Trust-root operational semantics — conferral planes, the acceptance edge, liveness-as-signal

These rules decide how a root of trust is conferred, accepted and un-trusted **on the wire**, and what standing a node has under a root at any instant. A trust root is the lineage of a genesis bundle (T5). An `infrastructure` community is a room under it. Everything here composes over the existing `attestation` + `delegates_to` primitives, with the `trust:*` dimensions of [CC 3.1.1](part_3_the_namespace.md#3.1.1) riding them ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). There are **zero new structural primitives** and one new envelope member: `attached_head_digest`, on the acceptance edge (T4a). The governance reading of the accord's reach under this model is not this section's. That reading, the halt's scope and its severance discipline, is stated at [CC 4.2.1](part_4_composition_governance.md#4.2.1).

**T1 — The base is a self-root, and it is never sufficient for federation (MUST).** The base is the reader's own `attestation(user → user)`, written at first run, and a node inherits it through the owner-binding above ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). Observation is the **zero state** and carries no scope. There is no `infra:observe` and there MUST NOT be one. What a party may observe is governed by the subject's consent, never by a capability the observer holds ([CC 3.3.1](part_3_the_namespace.md#3.3.1) / [CC 5.2](part_5_transport_substrate.md#5.2), [CC 2.7.5](part_2_the_grammar.md#2.7.5)). A scope there would invert consent. The base floor alone confers **no federated capability**. With no live *external* trust root, a substrate MUST disable federated agent capabilities and manifest validation, server-tier and fail-closed. The un-federated deployment keeps its data and its owner's own access on the base, and runs no agent and serves no directory or seat until a root is attached ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Attaching a root resumes federation. Detaching returns the deployment to the floor rather than to a broken state.

**T2 — A conferral travels on exactly one of two named planes, and the plane is never inferred.**

| Plane | Confers | Mechanism |
|---|---|---|
| **Ceremony** | root **identity** | a row counted over the holders of the bundle in force, at a strict majority, naming that bundle in `refs.head` ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Roles are carried **inside** the counted payload, and the count is verified against the bundle the evaluating node holds in force. The bundle's own count seats the nodes it lists in `serve_nodes` ([CC 4.2.1](part_4_composition_governance.md#4.2.1)). The plane is named by the count, never by a granter-declared field |
| **Delegation** | operational **capability** | a live `delegates_to` row bearing the scope, resolved at use against a root the evaluating node trusts ([CC 2.7.5](part_2_the_grammar.md#2.7.5)) |

A reserved-prefix role is conferred on the plane that matches what it *is*. `detection:*` ([CC 3.4.8](part_3_the_namespace.md#3.4.8)) is a **capability** and is conferred by **delegation**. Gating it on the ceremony plane would require accord-holder hardware tokens to stand up a routine detector. That gate fails closed on every legitimate operator and leaves each newly minted root *less* able to equip its own. Root identity is conferred by **ceremony**, which is what makes a root. Every root is a bundle minted by the same ceremony ([CC 4.2.1](part_4_composition_governance.md#4.2.1)). Delegation confers capability under a root and never makes one. **Neither plane is privileged**, and neither bypasses T3 ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). A reserved-prefix role whose conferral mechanism is left unnamed stays self-assertable, and this pairing closes that hole. Roles carried inside a counted payload are what the counted signers signed, and are never the gate ([CC 3.4.7](#3.4.7)).

**Standing over time: rotation is a `supersedes`, compromise is a `withdraws` (normative).** A delegation is resolved at use, and the grammar distinguishes the two ways a grant ends.

- A grant is **superseded** when the root issues the successor grant, to a rotated key or with a changed scope, as a `supersedes` on the old one. A superseded grant keeps its lineage: a claim that names a head at or before the successor's counts at that head, and a reader walks the `supersedes` chain to find it.
- A grant that is **withdrawn** or tombstoned has no successor and no lineage to walk. Standing under it is gone at once for every later use, and, where the key is revoked as compromised, back to its `revoked_after` bound. That is the compromise response (T3 — un-trust fails closed, emergently).

A key-plane `revoked_after` bound composes with both, as it does everywhere ([CC 2.6](part_2_the_grammar.md#2.6)). No second mechanism is needed: rotate by superseding, and withdraw only to repudiate. A delegation ends by `supersedes`, by `withdraws` or at its own stated end. An act at the end's head or before counts where it was made. It is in force afterwards only under a clean receipt ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

**T3 — The un-trust lever is one row, and no conferral may substitute for it (MUST).** Every conferral, on either plane, MUST additionally pass the *evaluating node's own* trust chain, which is its owner's ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). That chain is:

- a live acceptance edge `delegates_to(owner → root)` bearing `trust:accepts:v1`;
- the `charter` member of the bundle in force, carrying each holder's recovery commitment over that holder's **public key material** (below).

A latched `constitutional` halt is **not** a leg of this chain ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). It pauses the effectful acts of agents under the root and moves no trust state ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). The agent's act gate and a host's gate before an admitted unit's effect ([CC 2.7.11](part_2_the_grammar.md#2.7.11)) are the only *gates* that read it. Reporting or serving the latch's state as a signal (a verdict field beside `drill_freshness`, the served halt status) is not a gate and is expected, since a halt must be observable. Conditioning any data door, conferral walk or transit decision on the latch's state breaks the rule of [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1): only those two gates read the latch.

Un-trust is therefore **one deletion**. Remove the acceptance edge and every downstream gate fails closed **emergently**: serve, agent capability, manifest serving, vouching, score validity. Nothing is special-cased, and there is no second revocation path to forget. A substrate MUST NOT admit any mechanism, however strong its ceremony, that confers capability on a node whose owner has not accepted the conferring root ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). The base self-root survives the deletion, so un-trust is nuclear but recoverable: attach a different root and resume.

**Acceptance is the owner's, and every key the owner holds reads it (MUST).** Trust is a person's, and a node inherits it from its owner. The acceptance edge is a person's row: any live key of the person's roster signs it as that person ([CC 3.3.6.4](#3.3.6.4)). A node or an agent reads the acceptance edges of its `owner_of` (*Who owns a key*, above). So one edge accepts a root for every node and agent the person owns, and one deletion un-trusts it on all of them. Where an owner and a key they own differ, the owner's edges govern. An owned key's own edge is read only while its owner has signed no acceptance edge at all, and then for that key alone. The owner's first edge ends that reading for good, so no running node is detached while it waits for its owner to sign. A person's own key has no owner and needs none. A `user` key and an accord holder's key ([CC 4.2.3](part_4_composition_governance.md#4.2.3)) are each a person's composite key, and each signs acceptance as that person. A `node` or `agent` key with no owner reads its own edge, and by the steward-binding gate above it may accept a bundle and serve under it, and nothing more. A reader weighing another key's acceptance applies the same reading, over the owner-bindings the reader holds. Wherever this Constitution says a node accepts, trusts or un-trusts a root, or holds an acceptance edge, the act and the edge are its owner's, and the node reads them. An authority's own acceptance edges, which carry the onward hops of [CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34), are signed by its authority set.

**A recovery commitment binds key material, never a name (normative).** Every pre-rotation or recovery commitment in this document is SHA-256 over the committed successor keys, each its composite COSE key exactly as stored on its key record ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). Its bytes are `[-16, SHA-256(CDE(["CEG-recovery/2", keys]))]`, where `keys` is the set of committed composite keys ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). Its known answers are the verifier's recovery commitment vectors ([CC 2.6.5](part_2_the_grammar.md#2.6.5)). The **CC 4.2.6 per-holder recovery commitment** is this over one key. A commitment of the earlier form is the one of [CC 8.11.14](part_8_appendices.md#8.11.14).

A commitment over key ids alone is non-conformant. A `key_id` of the earlier form carries a 10-character (50-bit) truncated fingerprint of the Ed25519 half and nothing of the ML-DSA-65 half, and a recovery key may sit unregistered for years. So whoever first registers a record under a committed id would satisfy an id-only commitment. At use, the door MUST recompute the element from the presenting key record's stored public keys and check it against the commitment. This holds at the CC 4.2.6 recovery and at every other door that reads a commitment. Membership of the id in a committed set is not the check, and a record that matches the id but not the key material is refused. A key with **no ML-DSA-65 half** cannot form an element. A producer MUST NOT commit to one, a door refuses one, and the member is never serialized as `null`. A recovery key is hybrid or it is not a recovery key.

**T4 — Liveness is a trust signal and MUST NOT be a validity gate.** A trust root is **valid until revoked**: by tombstone, `withdraws`/`recants` or supersession. It is never valid only until a timer lapses ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). It is never revoked by a halt, which reaches an agent's act gate and an admitted unit's effect, and no root ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). The accord drills are the liveness signal, banded like every other signal in the system: **0–90 days green · 90–180 yellow · 180+ or never red**. The band is reported on the trust surface and never ANDed into validity. A substrate MUST NOT treat drill staleness as a leg of root validity, key validity, or conferral validity. The ≤ 90-day refresh cadence of the `accord:lifecycle` heartbeat is not a validity leg either ([CC 3.4.1](part_3_the_namespace.md#3.4.1)). As one it would give a compiled genesis seed a shelf life and darken the whole mesh at one instant.

**T4a — Attaching is gated on freshness; attached is not (MUST).** T4 governs a root a node already holds. It says nothing about the moment of *attaching*, and that silence is the rollback hole. A consumer may be fed a stale-but-valid lineage: an old bundle, a chain cut before a later bundle, a chain that verifies because nothing in it points past itself. That consumer attaches to a root whose later bundles it will never see. The rule therefore splits the two moments, and it measures freshness on the Receipts of the named Transparency Services, never on the holders' statements.

*What attaching needs.* The gate applies when a consumer **attaches** a root and when it **re-roots** ([CC 4.4](part_4_composition_governance.md#4.4)). The consumer MUST then hold the lineage's current **head**, the bundle in force, with Receipts for it from `receipt_quorum` distinct services of the set T6 verifies it against. The newest *counted* Receipt MUST be issued within **`attach_window_secs`** before the acceptance edge's own signed instant. T6 defines the head, the Receipt and the quorum. The age runs from the Receipt's issue time to the edge's `asserted_at`, and no node's clock enters it. The edge's own instant is held to the skew rule of [CC 2.6.7](part_2_the_grammar.md#2.6.7) at its first admission, as any row's is. The head's own `asserted_at` is not the freshness instant. A healthy lineage whose bundle is a month old is attachable, because its services issued Receipts for it yesterday. A head whose Receipts are older than the window is not invalid and proves nothing against the root; it is *insufficient to attach*.

*The gate on the edge.* The acceptance edge `trust:accepts:v1` that attaches a root (T3) MUST carry, in its signed envelope, the `attached_head_digest` of the head it attaches on. Its CWT `sub` is the lineage's name, and the edge carries no `refs.head` and no `scope`. Every such edge of this form is a new edge, since nothing of the earlier mesh comes across ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)), so it always carries the member. An acceptance edge whose `sub` is no lineage attaches no root and carries none ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). An edge on a head whose counted Receipts are older than the window concludes nothing and attaches nothing, reported as `trust_root_head_stale`. An edge on a head with fewer counted Receipts than the quorum concludes nothing in the same way, reported as `trust_root_head_unreceipted`. This is a write-side gate, deliberately, for this one row kind. The gate runs on the edge's **first admission only**. A restore or replication of a node's own already-admitted edge does not re-run freshness, or T4 would be breached by the node's own backup. A replayed edge re-attaches on nothing, because its digest is checked at that admission.

*An edge that names no head.* An edge **whose record carries no `attached_head_digest`** stays valid, by T4, on every later put, replication or restore of that same edge. It is read as naming the head the node held when it was admitted. Only a **new** edge is gated. A new edge that names no head is refused with `trust_root_head_unnamed`, whether or not the charter names services. Where the charter names none, the head the edge MUST name is the anchored one. A new edge that names any other head concludes nothing; it is never refused for that.

*A row with no label.* **A new row with no `trust:{job}` label gives no acceptance and no grant.** T3 names the acceptance edge by its label. A reader that inferred the job from the row's direction would let an edge skip this gate by omitting the label. Unlabelled rows a node already holds keep their reading under T4.

*After the edge is written.* Once the edge is written, T4 governs without exception. The root is valid until revoked, and a lapsed window never detaches a running node ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). `trust_root_valid` reads neither the window nor the cadence. A node that cannot reach a fresh head keeps running on the root it holds.

*The window and the charter.* `attach_window_secs` MUST exceed `receipt_cadence_secs` plus the skew tolerance, so that an honest lineage is always attachable. The rollback exposure at attach is then `attach_window_secs` plus the skew tolerance: the oldest world a fresh consumer can be shown. The window, the cadence, the quorum and the named services are members of the bundle's `charter`, carried in the signed bytes ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). The window and the cadence are integers in seconds, the quorum is a count, and `transparency_services` is a set of identity references. So changing any of them is a later bundle counted over the holders, an amend, never a configuration edit. A root whose charter declares no window is attachable only through an out-of-band anchor to a specific head. That anchor is T5's fingerprint comparison, made against the object id of that head. `ciris-canonical` is a room and has no charter. The shipped defaults of the accord's charter are stated in [CC 5.3.4](part_5_transport_substrate.md#5.3.4).

*What the rule does not do.* What this rule does not do is bounded on purpose: it puts no expiry on an attached root and it does not make the drills a validity leg. An expiring root would let one dead timer un-federate every honest node at once, which is the failure T4 exists to forbid.

**T5 — One genesis artifact, honestly scoped.** The portable trust-root bundle is the **only** genesis artifact: charter, conferral, and at least one serve node. A bare record list is not a seed and MUST fail to parse. Genesis self-verification is scoped to **tamper-evident**, never to authentic. An attacker's bundle self-verifies identically, so out-of-band fingerprint comparison at attach time is a first-class step, not an optimization.

**The root is the bundle's lineage (normative).** The root a node accepts is the lineage of a genesis bundle, named by its `family_key_id` ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Its charter is the bundle's `charter` member, its conferring roster is the bundle's `holders`, and its seats are the bundle's `serve_nodes`. A grant from the root is a row counted over the holders of the bundle in force, and it names the bundle it is counted over. `ciris-canonical` is a name and no id: it names an `infrastructure` room with a derived id, founded after the genesis by a birth row its founders sign. The room is no root and no part of the pin, and nothing a node holds from the genesis contains it. A node learns it by being served its birth row and roster rows by a node that holds the room. The node admits the birth once every listed founder's voice is held and every founder meets the founder predicate against the bundle the node holds. Otherwise the birth is held. The room confers nothing on a node that has not accepted the bundle. There is no other kind of root. A key that signs a charter about itself is no root, and a node accepts none. Whoever wants a root of their own mints a bundle by the same ceremony ([CC 4.2.1](part_4_composition_governance.md#4.2.1)), and a node MAY accept several lineages or none. A node that has accepted none is rootless: it stands on its own self-root (T1), and what needs a root waits.

**T6 — A root's head is receipted by named Transparency Services, and two receipted heads are equivocation (MUST).** Two versions of one head of a family or community roster are tips, and the roster is their fold, as the kernel states ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). Keys that met the count of any past head can sign a fork on it, which unlists members and never lists one, and moves only a reader with no acknowledgement of its own ([CC 2.7.9](part_2_the_grammar.md#2.7.9), [CC 3.3.4](#3.3.4)). A holder majority that shows two bundles to two nodes produces two internally consistent worlds, and no node can tell. The answer follows SCITT (RFC 9943, RFC 9942): a Transparency Service registers the head in its own log and issues a Receipt for it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 5.3.1](part_5_transport_substrate.md#5.3.1)). The obligation is stated for ledgers at item 4 of [CC 3.3.10.1](part_3_the_namespace.md#3.3.10.1). This rule binds it to the object that matters most.

*The lineage, and its head.* The only root lineage is a genesis bundle's (T5). Its head is the bundle in force, which a later bundle names as `prev` ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). An `infrastructure` community is a room and has no root lineage of its own. A room's roster version is a room matter and is no root head ([CC 3.1.3](part_3_the_namespace.md#3.1.3)).

**The head is the bundle in force (normative).** A lineage is a chain of bundles. The first bundle is counted over every holder it lists, and each later bundle over a strict majority of its predecessor's live holders, at least two where it lists more than one ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 4.2.6](part_4_composition_governance.md#4.2.6)). Each holder's statement over a bundle is its proof of life and its yes, and nothing more is signed. That bundle **is** the lineage head. There is no separate head object and the mint signs nothing extra. Each head is known as follows.

- Its **digest** is the bundle's object id ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)), and `attached_head_digest` names a head by it.
- **`prev_head_digest`** is the object id of the bundle it succeeds, carried as `prev` in the bundle's `refs` and absent at genesis, and descent is that chain.
- Its charter is the bundle's own `charter` member. A head carries no separate charter digest, so a fork cannot carry another charter under the same head.

**The bundle in force at a node (normative).** The bundle in force at a node is the bundle of the lineage that the node's owner has acknowledged, read by that reader's line ([CC 2.7.9](part_2_the_grammar.md#2.7.9)). It is read per node, and it is never a global fact.

*What moves the head.* A later bundle moves it, and nothing else does. That bundle is an amend that adds, removes or swaps a holder, seats or unseats a serve node or changes the charter, or it is a holder's recovery ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). **The duty is the holders'**, because only their count produces a bundle. The single exception is a holder's own key recovery: a later bundle under that holder's recovery key that changes only its own seat ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). The holders answer a key revocation of a holder or a seat by a later bundle, and no timer binds them to it. The substrate enforces the consequences and never synthesises a bundle. There are three consequences, and no others.

- **(i)** A later bundle whose `version` or `family_key_id` disagrees with its `prev` is Invalid ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)).
- **(ii)** A key revocation of a holder or a seat that is older than one cadence, and that no later bundle answers, marks the lineage's head **lagging** (`lineage_head_lags_roster`). A Transparency Service issues no Receipt for a lagging head. A Receipt on one is kept and does not count toward the head's quorum, so attaching on it goes stale through the T4a freshness gate.
- **(iii)** The revocation itself still **takes effect by its own terms** ([CC 2.6](part_2_the_grammar.md#2.6)). The bundle in force is the authority on who holds a seat, the head is the authority on what a fresh consumer may attach on, and a revocation never waits on a ceremony.

Where the charter names no services there is no Receipt to withhold, so a lag is reported and nothing else changes. The holders are never on a timer. The cadence is the **services'**. Each named service re-issues a Receipt for the head in force, unchanged, at least once per **`receipt_cadence_secs`**. Naming puts no duty on a service: one that falls silent breaks no rule, and its Receipts age out of the window. Silence is then detectable rather than merely absent, and a stable lineage stays attachable without a ceremony.

*The genesis head.* The accord's genesis head is the first `ceg-genesis-bundle/2`, pinned by its object id with everything in it ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 5.3.4](part_5_transport_substrate.md#5.3.4)). A community's founding record is its members' own row. It is anchored through the standing the bundle gives its members.

*Receipted.* A Transparency Service keeps its own append-only log. It registers a head there as a Signed Statement and issues a Receipt for it. The Receipt is a `COSE_Sign1` with an inclusion proof, and it rides in the statement's unprotected header under label 394 ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 5.3.1](part_5_transport_substrate.md#5.3.1)). No service signs inside another's log, and none cosigns another's root. The audit log a node keeps of its own rows is no Transparency Service. A head is **receipted** when Receipts for it are held from at least **`receipt_quorum`** distinct services that the charter's **`transparency_services`** names. A receipted head is **fresh** when its newest counted Receipt was issued within `attach_window_secs` before the attaching edge's own signed instant (T4a). `transparency_services` is a set of at least two identity references inside the charter's signed bytes. Each names a composite key by its key record's row id, which the bundle cites. The set is changed only by a later bundle, an amend ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). A consumer never fetches the set from the route it is attaching to. The set needs no delegation walk to verify, which is what lets a node that holds no root yet verify a Receipt. `receipt_quorum` MUST equal ⌊|`transparency_services`|/2⌋ + 1: a strict majority of the set, and at least 2 ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A charter declaring any other quorum is refused at admission, `receipt_quorum_mismatch`. A service registers one head for each subject and position. Two receipted heads at one position then require one service to have issued Receipts for both, and its two Receipts name it.

**Naming a service confers nothing and asks no consent (normative).** A service counts for a lineage because the charter names it and it issues Receipts, and for no other reason. The set is counted by the holders and travels in the bundle, so nothing else has to be walked to verify it. Naming confers no standing on the service and puts no duty on anyone. The service's part is its own signed act, the Receipt, and no acceptance ceremony stands before it. A service that issues no Receipts does not count, and it stays in `n` until a later bundle drops it. The effect is therefore only ever toward *fewer* counted Receipts: a harder attach, never a detached node (T4). A node attaching for the first time holds no root to resolve a delegation against. So a delegated duty is **neither required of nor sufficient for** a named service.

*Independent.* A named service is **independent** of a lineage when all three of these hold.

- It is not a holder of the lineage.
- It is not a seat of it.
- It is not owner-bound or steward-bound ([CC 3.2](part_3_the_namespace.md#3.2) `is_steward_bound`) to a holder or a seat of it.

A lineage's own holders and seats do not count as its services, so a serve node of the accord's bundle is no independent service of the accord's lineage. Independence is read against the bundle the Receipt is for and the owner-bindings the reader holds. A later change of role neither voids an earlier Receipt nor validates one. A head with Receipts from fewer than the quorum of independent services is unreceipted for this rule.

*The predecessor's set.* A Receipt for a head is verified against the `transparency_services` of that head's **predecessor**, and for the first bundle against its own charter. A later head is never verified against its own charter, which a fork head chooses. A change of the set therefore takes effect at the head that carries it and is receipted by the set before it. This is the ordinary rotation-chain shape, so the set can turn over without a moment in which no one watches.

If the predecessor's set cannot reach its own quorum (its services revoked or gone), the lineage cannot turn its set over by itself. The holders then name a new set by a later bundle on the ceremony plane (T2). The head that carries it is receipted by the *new* set, and the substrate records `hard_case:lineage_directory_reseated` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)). A consumer treats that head like any other whose predecessor's set it cannot verify: attachable only through an out-of-band anchor to that specific head (T5).

A consumer SHOULD obtain at least one counted Receipt directly from the service that issued it, rather than from the node it is attaching to. An aggregator then cannot select which Receipts a consumer sees. The cadence IS the equivocation-exposure window and MUST be stated, never implied zero.

*No services named (normative).* `receipt_cadence_secs`, `receipt_quorum` and `transparency_services` are present together or not at all, and `0` is never written. A charter that carries only some of them is refused, `transparency_members_partial`. A charter that carries none of them **names no services**, and no Receipt counts. There is then no timer and no obligation. A head counts as current when it is counted by the holders and descends by `prev_head_digest` from a head the consumer holds out of band. At genesis that head is the pinned bundle ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). T4a's attach gate reads as *attach only through an out-of-band anchor* (T5): no head is fresh by Receipt, so none is attachable by Receipt. The residual is stated: with no services named, a holder majority that shows two heads to two nodes is not detectable on the wire until a row crosses between them, and the two heads are then tips that fold.

**Naming services is counted as seating a canonical node is**: by a strict majority of the predecessor's live holders, with no proposal ([CC 2.7.5](part_2_the_grammar.md#2.7.5), [CC 4.2.6](part_4_composition_governance.md#4.2.6)). The ceremony is a later bundle, an amend ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)), whose charter carries `transparency_services` with its `receipt_quorum` and `receipt_cadence_secs`. Independence is judged at the bundle that names each service. A later bundle that changes the set states `receipt_quorum` as ⌊n/2⌋ + 1 over it. The amend does not need every holder. The head that first names services is judged under its predecessor's charter, so it is current on the holders' count. From the next head onward every rule of T6 applies. A `receipt_quorum` other than ⌊n/2⌋ + 1 stays refused.

**A charter silent on `receipt_quorum` names no services.** That is the reading the forward-compatibility table gives an absent member ([CC 2.1](part_2_the_grammar.md#2.1)). Receipts count only by an explicit, valid value. A substrate MUST NOT substitute an internal default. **`n` is the size of the `transparency_services` set in force for the head being judged.** That set is the one the head's predecessor carries (the predecessor rule above). It is not that of any later charter, and it is not a count at the consumer's instant.

*Equivocation, in two tiers.* Two heads of one lineage at one position, neither descending from the other, that each hold a receipt quorum are **equivocation**. The position is the bundle's `version`. The substrate MUST raise `hard_case:lineage_equivocation` carrying both digests and both sets of Receipts ([CC 3.4.2](part_3_the_namespace.md#3.4.2)). The two heads are tips, and the lineage is their fold, as a roster's is ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). No head waits on an adjudication, and no arrival order freezes one. Two nodes that hold the same rows reach the same verdict. The hard case is a record, and it moves no head.

**Two successors of one bundle (normative).** Two later bundles counted on one bundle are both tips, and no rule picks one. A bundle's **regime** is its `charter` without `recovery_commitments`, compared as one value by its deterministic encoding ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). Until a join names the tips, a reader acts on the fold of the tips where their regimes are equal ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). Where their regimes differ the tips do not fold, and the reader acts on the holders and seats common to them. A join is a later bundle that names each tip as a predecessor ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A grant exists where it is counted over the live holders of the bundle it names and that bundle's charter covers it. It names the newest bundles in its signers' own past. A grant resolves for a reader only while its voices are a strict majority of the holders in force at that reader, and only within the scope in force there ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). A holder seated later adds its voice by signing the same grant. A key that a recovery retired is no voice. A grant therefore lapses when its voices stop being such a majority, by holders leaving or by holders being added. It resolves again when enough of the holders in force have signed it. A grant made under either successor stands as a row. Two joins that name the same predecessors, neither in the other's past, are tips that fold where their regimes are equal. Where their regimes differ they are contested, `genesis_join_contested`, and neither stands. The reader then acts on what it held before them, until a bundle names both. The contest is reported as a fork is reported, and it is a state, not Invalid. A holder who signed both successors is visible in the rows, and nothing in the fold penalises it. The cost is stated: a count at the earlier bundle can mint a second successor, and grants under it.

*Checked.* These readings are derived from the roster fold of [CC 2.7.8](part_2_the_grammar.md#2.7.8), and they are not yet run for a bundle.

A **fork attempt** is a head counted under the lineage's holders *at that head's instant* that does not descend from the lineage's receipted head. Validity at that instant is read by the `revoked_after` read-time rule of [CC 2.6](part_2_the_grammar.md#2.6). A fork attempt is not equivocation. It is recorded once per `(lineage_key_id, fork point)` as `hard_case:lineage_fork_attempt`. The fork point is the nearest ancestor **on the receipted chain**, so a chain of forks off a fork shares one point. A service that registered the other head issues no Receipt for a fork attempt. Further attempts off the same point are counted and not stored. A fork attempt is a tip, and it folds as any tip does. Holders revoked at head five can sign forks off head four forever, and none of them moves a reader that acknowledged head five ([CC 2.7.9](part_2_the_grammar.md#2.7.9)).

A consumer MUST NOT silently adopt a first-seen fork ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). No lineage is settled by which version a node saw first: a Receipt gates attaching (T4a) and picks no tip, and the tips of a root fold as those of a room do. Holders recovering from their own restore re-sync the head from the named services' logs before they sign, exactly as a ledger owner does. The head a consumer needs inside T4a's attach window is *this* receipted head: one object serves both rules.

**A room keeps none of this for its roster (normative).** A room keeps no attach window, cadence or quorum of its own for its roster, and its roster head is no root head. A room MAY name `transparency_services` and `receipt_quorum` in its record, for its accountable streams only ([CC 5.3.3.8](part_5_transport_substrate.md#5.3.3.8)).

**T7 — Liveness margin and the stalled state of an `infrastructure` room (MUST).** The `infrastructure` conformance requirements above forbid `founder_only`, `unanimous` and bare `majority` so that no single founder can admit alone and no growable core needs all-N. Under the absolute-M reading that protection holds at founding and erodes with the first exit ([CC 4.4.3.18](part_4_composition_governance.md#4.4.3.18)). Three founders at `quorum:2/3` lose one, and the two who remain both have to sign. From that instant any one of them stalls the room, and recovery routes through the same two. A root's liveness is settled apart: it is its bundle's holders, with a floor-of-1 fire, and nothing there reaches an `infrastructure` community's roster ([CC 4.2.6](part_4_composition_governance.md#4.2.6)).

*Scope.* T7 is a liveness rule for an `infrastructure` community's own roster, counted over its founders. It is no leg of any root's standing, and T8 never reads it. A root's liveness is that of its bundle's holders. An amend counts at a strict majority of the predecessor's live holders. A halt is one holder's row, and a recovery is one holder's later bundle under its recovery key ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). A `geographic` community evaluates over its current member set and needs no margin.

*One founder predicate.* Founder eligibility under *Infrastructure does not vote* is **one predicate**: a `user` key named by a row counted over the holders of the bundle in force, or a current holder of that bundle. It is applied identically at admission and in the active founder set below. A key that admission seats as founder and the fold does not count would leave the room born stalled.

*The active founder set.* Founder *f* counts at instant *t* iff all four of these hold.

- *f* was seated as founder by the base row or an admitted widening whose `effective_at ≤ t`.
- No admitted revocation or `withdraws` of or by *f* has `effective_at ≤ t`.
- *t* < the effective `revoked_after` of *f*'s key (the minimum across its revocations, [CC 2.6](part_2_the_grammar.md#2.6)).
- *f*'s `identity_type` **as read at its seating row** does not include `node` (*Infrastructure does not vote*).

A later key record that adds `node` is a resignation at that record's `asserted_at`, so no `node`-bearing seat ever moves a state by being one. In this fold a resignation and a removal are read alike: each takes the seat out of the count. Everywhere else the leaf decides which it is ([CC 3.1.3.2](#3.1.3.2)).

*Live and stalled.* Take a room in scope with `consensus_protocol: quorum:M/N`, where `M ≥ 2`. It is **live** while its active founder set holds at least **M + 1** signers and **stalled** when it holds M or fewer. At exactly M every remaining founder is a veto, and below M no founder-quorum act is possible. `quorum:1/N` is non-conformant for the same reason `founder_only` is.

Stalled is a **declared state**. The substrate that admitted the row whose `effective_at` moved the count MUST emit `hard_case:community_liveness_stalled` with its `event_id` keyed on that row, and `hard_case:community_liveness_restored` the same way on recovery ([CC 3.4.2](part_3_the_namespace.md#3.4.2)). For a `revoked_after` crossing, that substrate is the one that admitted the revocation row. Peers re-derive the verdict from the rows and do not emit, and between the two events any fold reproduces the state.

A stalled room is **valid but non-admitting**, and *non-admitting* means exactly this: no roster widening or removal by the founders' count until the margin is restored. Everything else is unchanged: its members serve, store and replicate, and its listing and its records stand. A stalled room moves no root's standing: nothing detaches, and no running node loses federation (T4).

*Recovery.* Recovery is by the **conferring body**: the holders of the bundle in force of the root the room stands under. It is never by the members, and never by the remaining founders lowering M (entrenchment, [CC 4.5.1.2](part_4_composition_governance.md#4.5.1.2)). The founders' count cannot admit the row that would restore it. So a stalled roster admits **exactly one row kind without that count**: a widening whose only change is the addition of a **founder** seat. Every line of this list holds of that widening.

- The seat is for a key named by a row counted over the holders of the bundle in force, at a strict majority, naming that bundle (T2). The key's `identity_type` includes `user` and excludes `node`.
- The counted row's `scope` MUST name this room's `community_key_id`, so a key named for one room cannot seat itself in every stalled room under the same root.
- The widening row is signed by the named key itself, and the counted row is its authority.

The substrate verifies the counted row, not a founder count. The conferring body does not thereby sit in the quorum; it exercises the power the room stands under. The residual is named rather than hidden. While the roster is stalled, the conferring body can widen the room's founder set, one seat at a time, with no founder-count act. For `ciris-canonical` that body is the holders of the accord's bundle. The founders of `ciris-canonical` are the accord holders themselves. There a founder seat is lost when its holder leaves the accord roster ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). The recovery widening seats a new holder, who signs it.

The exception is bounded the way a restore-only power is bounded. It can only *add* a named human founder, only while stalled. It can never remove a seat, change `M`, the protocol, the basis or the subkind. So it cannot be a seizure vector, and it removes the veto rather than relocating it. For `ciris-canonical` this is a row counted over the accord bundle's holders that names an added founder.

*Founding and floors.* A room in scope MUST be founded at **N ≥ M + 1** active human founders. Founding at N = M is non-conformant. An admission floor that *raises* the effective M is itself a liveness reduction: a floor above the strict majority, or an unknown protocol read as unanimity. Such a floor MUST be refused at the founding row's admission and MUST NOT be applied at read time. A reader reads the protocol the row declares. Resignation stays one row: this rule does not slow an exit; it makes the exit's cost loud.

**T8 — The standing verdict is a state machine, and the machine is the normative object.** Four things each fix one edge of the same question. They are T1–T6, the stable-id current-state resolution of [CC 3.5.1](part_3_the_namespace.md#3.5.1), the instant discipline of [CC 2.6.7](part_2_the_grammar.md#2.6.7) and the holders' count of [CC 4.2.6](part_4_composition_governance.md#4.2.6). The question is *is this node rooted at instant t?* Prose spread across several rules cannot show that it covers every corner of that question. The verdict is therefore stated once, as a function **V(rows, t)** an implementer can check and a model checker can exhaust. *t* is a signer-stamped instant, never the evaluating clock. The skew rule gates T4a's attach refusal only, never V ([CC 2.6.7](part_2_the_grammar.md#2.6.7)). The only instants V reads are a key revocation's `revoked_after` bound and a row's own stated end. The end of a standing enters V by the head its row names, never by an instant ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

*States.*

- `Rooted` — a live chain runs from the self-root the evaluating node inherits (T1) through its owner's `trust:accepts:v1` edge (T3) to a head of a bundle's lineage (T5). The bundle's charter carries a recovery commitment for each holder and a scope set covering at least `infra:serve` and `infra:attest`. The lineage has a current head under T6 (receipted, or anchored out of band where the charter names no services). A strict majority of the bundle's holders is live ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). A holder is live while the key the bundle in force seats for it has no revocation in effect. Holder custody ([CC 4.2.2.1](part_4_composition_governance.md#4.2.2.1)) is an admission gate at the seating bundle, never a leg of V — an attestation chain can lapse without a row, and V has no inputs but rows ([CC 2.7.1](part_2_the_grammar.md#2.7.1)).
- `Stalled` — every leg of `Rooted` holds except the holders' margin: fewer of the bundle's holders are live than a strict majority. The root is valid and seats nothing new ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). T4 holds: nothing detaches, and a node whose acceptance edge is written into `Stalled` is federated.
- `NotRooted` — otherwise, including: no acceptance edge; the edge withdrawn, recanted or tombstoned; the edge's signer past its effective `revoked_after`; the charter missing a recovery commitment or its scope. At attach time only, it also includes a head whose Receipts fall out of the count: the services that issued them revoked before the Receipts' issue time, or the named set collapsed to services that are not independent. At attach time only, it includes a head whose counted Receipts are older than `attach_window_secs` (T4a). Each attach-time clause is never a leg of V for a node already attached (T4).

*Inputs.*

- The lineage's heads and the Receipts held for each;
- the bundle in force: its `holders`, its `serve_nodes` and its `charter`;
- `withdraws`, `recants`, tombstones and `revoked_after` bounds;
- each seat's `identity_type` at seating;
- the acceptance edge the evaluating node reads (T3) and the `attached_head_digest` it names (an edge whose digest does not verify under (viii) is read as naming that head's nearest verifying ancestor, so T4 holds);
- the halt latch **as it reaches this node** ([CC 4.2.1](part_4_composition_governance.md#4.2.1): a live accord edge at the instant this node's store admits the row and latches);
- and *t*.

*Transitions.* Every transition is a row, or the crossing of an instant a row declares, and the machine names which moves which state:

- the acceptance edge written (`NotRooted → Rooted`, or `→ Stalled` where the live holders are short of the margin at that head);
- the edge deleted (`→ NotRooted`, one row, T3);
- a key revocation or `revoked_after` crossing that leaves fewer live holders than a strict majority (`Rooted → Stalled`);
- a holder's recovery, a later bundle under its recovery key, that restores the majority (`Stalled → Rooted`);
- a later receipted head that removes a leg (`→ NotRooted`); a bundle that drops a recovery commitment or the scope is malformed, so no counted bundle makes this move ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11));
- a competing head, receipted or not: it is a tip, and V reads the holders of the fold of the tips (T6);
- a `revoked_after` lowered below a head's `asserted_at` (see viii).

A `constitutional` halt and its resumption move no state here ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)). An edge deleted during a halt stays deleted because deletion is its own row, not because the halt did anything to the verdict.

*What never happens — the invariants a model MUST prove.*

- (i) A seat whose `identity_type` at seating includes `node` never moves a state by its own signature.
- (ii) V(rows, *t*) is constant on every interval of *t* that contains no `effective_at` and no `revoked_after` of any row — a lapsed timer (drill staleness, an expired `attach_window_secs`, a missed `receipt_cadence_secs`) never moves `Rooted` or `Stalled` to `NotRooted`.
- (iii) A `withdraws` or a resignation reaches acts by the head it names: an act at that head or before counts where it was made, and no instant enters that reading ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). A key revocation reaches behind only through its `revoked_after` bound, per (viii).
- (iv) The edge-written transition is enabled only on a head whose counted Receipts are fresh and at least `receipt_quorum`, or, where the charter it is judged under names no services, on the head held out of band (T4a, T5). A stale or under-quorum head never yields `Rooted` on attach (a guard on the transition, with the served head as environment input).
- (v) A `constitutional` halt moves no state here: *V* at *t* is the same with and without a latched halt, whatever roster rows land between ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1): it reaches an act gate and an admitted unit's effect only).
- (vi) Deleting the acceptance edge is sufficient for `NotRooted` from any state, and from `NotRooted` *for want of an edge* nothing but a new edge naming a head re-enters `Rooted`. No conferral does, however strong its ceremony (a halt resumed, or a head receipted again, re-enters on the edge that never left; [CC 2.7.1](part_2_the_grammar.md#2.7.1)).
- (vii) V(rows, *t*) is independent of the order in which the rows arrived — the fold commutes — so it is byte-equal on every node holding the same rows. It holds with no exception: a fork of a root's lineage is folded and never frozen (T6).
- (viii) A `revoked_after` lowered below a receipted head's `asserted_at` is applied at read time, fail-closed, as [CC 2.6](part_2_the_grammar.md#2.6) says. For such a revocation *v* and head *h*, V(rows ∪ {*v*}, *t*) equals V over the rows with *h* and every head descending from *h* removed, for all *t*. The lineage's current head is the latest receipted head that still verifies, and the signer leaves the live holders from the bound onward. This is the one input that moves the verdict backward in instant order, and it is the intended one — a Receipt records that a service registered a head; it does not make a compromised key's signature good. (viii) reads every later bundle: a bound on a holder's key never unmakes the first bundle ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). A holder's key revoked with no bound takes that holder out of the live holders and unmakes nothing of the first bundle, so that row moves `Rooted` to `Stalled` and never to `NotRooted`.

*Evidence.* A mechanized model of this machine, checked for (i)–(viii) over bounded founder sets and instant orderings, is the standing-verdict model, pinned by the register as `CLM-standing-verdict`.

## 3.3 `content-ingestion` — Content-ingestion prefixes

NodeCore ships an open set of `external_content` sub_kinds with three feed surfaces (local / community / global) composed against `cohort_scope`. See [CC 4.4.3.13](part_4_composition_governance.md#4.4.3.13) Tiered-Scope Composition pattern.

**1+4-preservation mechanism (stated once for all CC 3.3.x subject_kinds).** Every subject_kind below preserves the [CC 1.7](part_1_foundation.md#1.7) 1+4 lockdown the same way. Each rides the existing `scores` attestation_type with the payload-level `subject_kind` discriminator carrying the wire slot. Each one's lifecycle/admission/revocation rides the existing structural composers (`supersedes` / `withdraws` / `delegates_to` / `recants`). Together that is **zero new structural primitives**. This is the integrity invariant of the whole Part: the federation gains rich content semantics without ever widening the structural surface a verifier must trust. Each subsection's closer states only its unique datum: the [CC 1.7](part_1_foundation.md#1.7) path number it confirms, plus any subject_kind-specific composition note.

### 3.3.1 `consent` — Consent namespace family

The wire-format primitives for subject-side consent authority over Contributions where the subject is named via [CC 2.3](part_2_the_grammar.md#2.3) `subject_key_ids`. This is autonomy at the wire format: the person a Contribution is *about* can grant, scope, and revoke its use, not only the person who produced it.

**Where the vocabulary is open, and where it is not (normative).** `consent:*` is a reserved family with a per-leaf emitter class, so "open vocabulary" cannot mean "any leaf, ungated". An ungated leaf on a routing-governing family is a forgeable transmission principle, which is the hole the reservation exists to close. The split is therefore between the **leaf** and its **parameters**:

- **The leaf set is closed and extended by catalogue entry.** The second segment of the dimension (`state`, `stream`, `deletion_sla`, `deletion_complete`, `decay`, `partnership_grant`, `partnership_accept`, `scope`, `replication`, `community_trust`) is exactly the set tabulated below. A new leaf ships the same documentation-only way every [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis vocabulary does: the addition is a registry entry, not an amendment. The entry MUST name the leaf's emitter class, drawn from the closed set {subject-side, producer-side, substrate-side}. A leaf with no named emitter class is unregistered, and a consumer MUST reject it rather than admit it ungated: fail-secure is the only reading that does not silently choose one of the two failures.
- **The parameters are open.** The `{kind}` / `{stage}` / `{days}` / `{version}` positions *within* a catalogued leaf are open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) — `consent:scope:train`, `consent:scope:share:cohort:family`, a novel decay stage. They need no ratification, because the emitter class is fixed by the leaf and a new parameter cannot change who may speak.

Forward-compatibility is preserved where it is real (new scopes, new streams, new decay stages arrive with no amendment) and withdrawn only where it would have meant *"accept a consent claim from an emitter no rule covers."*

Canonical leaves and their emitter classes: below.

| Prefix | Description | Polarity | Emitted by |
|---|---|---|---|
| `consent:state:{granted\|revoked}` | Subject's stance on the target Contribution. Closed-set stance values; `revoked` overrides prior `granted`. **Common case**: bare `scores` from a subject_key_id of the target. | enumerated | subject_key_id |
| `consent:state:expired` | Lapse of a grant when `valid_until` passes without renewal. **Signed by the node that holds the grant and saw it lapse, under `infra:attest`** ([CC 3.4.7](#3.4.7)) — it records an observed clock event, not a stance, so it is the one `consent:state:` value whose emitter class differs from its siblings. Matched by the [CC 3.4.7](part_3_the_namespace.md#3.4.7) longest-pattern rule, which is what keeps it from being read under the subject-side `consent:state:` rule. | enumerated | the node that holds the grant |
| `consent:stream:{kind}` | Pre-packaged stream bundle. Recommended canonical kinds: `temporary` (14d auto-expire, default), `partnered` (bilateral + persistent — the subject's data-retention and learning choice, never a veto over the subject's data choices, [CC 4.4.3.19](part_4_composition_governance.md#4.4.3.19)), `anonymous` (decay-protocol target). Open vocab; recommended, not mandatory; other agents MAY compose other streams. | enumerated | subject_key_id |
| `consent:deletion_sla:{days}` | Producer's commitment at publication: time-to-delete-after-revoke. Numeric value carries the window. It is one mechanism with the envelope's `deletion_window` ([CC 2.1](part_2_the_grammar.md#2.1)), and its one breach token is `hard_case:deletion_window_breach` (D2 below). Composes with [CC 4.4.3.25 Policy K](part_4_composition_governance.md) SLA-breach watcher. | signed | attesting_key_id (producer) |
| `consent:deletion_complete` | Producer's attestation that subject-revoked content has been evicted from local stores. Evidence toward D1 below; the watcher is cancelled only by a `withdraws`, `supersedes` or hard deletion of the row. | positive-only | attesting_key_id (producer) |
| `consent:decay:{stage}` | Emitted by the party **running** a multi-stage decay protocol as each stage is reached — for the agent's 90-day decay that is the agent's consent module, the only party that can observe a stage. The substrate lets an un-marked or withdrawn item descend on its own clock — fewer holders, then none — which is eviction, not a protocol stage, and it emits no `consent:decay:*` row. Canonical stages: `identity_severed` / `patterns_anonymized` / `complete`. Open vocab; other agents MAY define other decay paths. A decay row is a **self-report** about the emitter's own processing ([CC 3.4.5.1](part_3_the_namespace.md#3.4.5.1)): it confers no right to be believed, and a peer weighs it as testimony. The substrate's own leaf in this family is `consent:state:expired`, which it emits for a grant whose `valid_until` has passed without renewal, with `consent_supersedes` naming the grant. | enumerated | agent — the protocol runner; self-report |
| `consent:partnership_grant` | Subject side of a bilateral grant; pairs with producer's `consent:partnership_accept` via `topical_relation:bilateral_pair`. | positive-only | attesting_key_id (the granting user); `subject_key_id` names the partner ([CC 4.4.3.20](part_4_composition_governance.md#4.4.3.20)) |
| `consent:partnership_accept` | Producer side of a bilateral grant. | positive-only | attesting_key_id (producer) |
| `consent:scope:{kind}` | **The scope of a grant is the `scope` member of the `consent:state:granted` envelope** — a bare string or an array of tokens naming what the grant covers. A `granted` whose `scope` names no token matches nothing, by design; one without the member is malformed ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)). Canonical kinds: `retain` (keep the bytes), `share` (propagate across federation), `analyze` (derive features / scores / classifications), `train` (use as training input), `publish` (publish to external systems). Open vocab with sub-scoping **in the token**: `retain:90d`, `share:cohort:family`. A token narrows by segment: a grant whose `scope` holds `analyze` covers a need of `analyze:capacity`, and a grant of `analyze:capacity` covers that need and no bare `analyze` need. A `consent:scope:{kind}` dimension row, if anyone emits one, is **descriptive** — no fold reads it and it confers nothing; this row stays registered so the family has an owner ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R1). `analyze` governs *continued processing* per [CC 2.3.5](part_2_the_grammar.md#2.3.5) **and is binding on emission for `capacity:*`**: the consent-before-scoring admission gate at [CC 3.4.5](part_3_the_namespace.md#3.4.5) refuses a federation-tier `capacity:*` row that names no grant of its subject covering `analyze:capacity`, addressed to the scoring community. A grant is addressed by its own placement: a composer holds it only where it is in that row's audience ([CC 5.2](part_5_transport_substrate.md#5.2)), and no member names a scorer. | enumerated | subject_key_id |
| `consent:replication:{version}` | **Directed node→peer replication grant** — a fabric node's standing, auditable consent to replicate a named attestation-prefix set to a specific federation **peer** named in `subject_key_ids[]`. The out-of-group peering consent (see [CC 3.3.7](#3.3.7)). Standing (not bound to a single target Contribution); revoked via `withdraws`/`recants`. Federation-tier. | signed | attesting_key_id (granting node) |
| `consent:community_trust` | **A node owner's grant that the node's sealed reasoning traces may be captured** for the community-trust plane (lens-core's per-seal consent gate; the *capture* gate of the three-artifact trace-sharing chain — capture here, ship by `consent:replication:{version}`, score by a `consent:state:granted` covering `analyze:capacity`). **Fold (normative):** rows are grouped by **`attested_key_id`** — the node whose traces are at issue. **Each party's consent is its own**, and each party's rows are folded apart from every other party's. A `withdraws` / `recants` is a **boundary, not a deletion**: a party's latest admitted revocation's `asserted_at` is that party's `R`. That party's own grants with `asserted_at ≤ R` are out of the fold, whichever row the revocation named, so revoking the newest grant never resurrects an older one. A party's revocation ends that party's consent, and only that party's own later grant, naming the revocation it follows, undoes it. A grant by another party does not restore it. Two concurrent grants of one party, neither in the other's causal past, both count and their scopes unite. Between two grants of a party where one is in the other's causal past, the later by instant is taken, the [CC 3.5.1](#3.5.1) default. No grant means no consent. Capture runs only while every party a grant binds has a live consent: a grant it signed or is named in, and no revocation of its own left unanswered. A revocation is therefore a **hard stop** no configuration overrides. **The grant MAY be authored by the node's owner:** attester = the owner — a live roster key of the owner's fedID ([CC 3.3.6.4](#3.3.6.4)) at the grant's `asserted_at` — and attested = the node whose traces are at issue, which is what scopes the grant; `subject_key_ids[]` names all three parties: the node, the key that is the node's owner at the head the grant names ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and the agent key that acts on the node. The node-authored form stays valid, and the fold below groups both forms by `attested_key_id`. Each named party may withdraw ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2); only the attester recants ([CC 2.4.1.4](part_2_the_grammar.md#2.4.1.4)), so under owner authorship the person holds recant and under node authorship only withdrawal — trace-sharing consent is the person's act, as [CC 3.3.6](#3.3.6) and `consent:replication` already have it. **Four readings the consent-plane model (pinned by the register) fixes:** a new owner's revocation door is this fold's and no other — its own grant or revocation, read as its own voice, never the old owner's seat; the agent key's withdrawal is folded like the owner's, a boundary `R`, and what a boundary excludes is grants only, never the traces already captured while a grant was live (the record stands, [CC 1.13.6](part_1_foundation.md#1.13.6)); `consent:state:*` rows on one subject use the same boundary fold party by party ([CC 4.4.3.30](part_4_composition_governance.md#4.4.3.30)), a party's latest admitted revocation's `asserted_at` putting every earlier grant of that party out; and a decay protocol that began under a grant runs to `complete` after a fresh grant is made — the fresh grant covers capture from its own `asserted_at` and resurrects nothing the decay removed. **Revocation authority (normative):** the node's owner MUST always be able to revoke. A grant the node emits for itself MUST list, in `subject_key_ids[]`, the key that is its owner **at the head the grant names** ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). That head is the owner-binding the node signs under ([CC 3.2](part_3_the_namespace.md#3.2)), never the receiver's current view. So a later ownership transfer neither admits nor un-admits a grant already made, and every peer reaches the same verdict once the binding rows have replicated. A grant whose binding rows have not yet arrived is held, as every owner-gated row is. The listed key's `withdraws` is then admitted under [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 2 whatever ownership later becomes; a node-emitted grant lacking that member is not counted on this leaf. A new owner does not inherit the old owner's revocation seat — it asks the node to re-grant, or emits its own grant, which is its own consent and restores no other party's. A grant from a key that is neither the node nor its owner at the head the row names ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) is not this node's consent and MUST NOT be folded as one. So an agent key's grant is never folded as a grant for capture. Its own later grant, with its revocation in its causal past, lifts that agent key's own revocation and no other, so its revocation is not permanent. A revocation is folded from those two keys and from the agent key a grant names, and from no other. | positive-only | the node's owner-binding chain — the owner, or the node it owns (self-or-owner, as [CC 3.4.5](part_3_the_namespace.md#3.4.5) reads `config:{scope}`) |

**What a `consent:state:*` row names (normative).** Each party's rows are folded apart, and who a party is, is stated once at [CC 4.4.3.30](part_4_composition_governance.md#4.4.3.30). An owner's consent row for a key it owns names the owner-binding in `refs.head` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). One that names no head concludes nothing, `act_names_no_head`. A key's own consent row exercises no standing and names no head. A consent row signed by a roster key of a self names the head of that self's key roster in `refs.also`, under the role `voice`, a set of exactly one. That head is the newest the signer holds in which the signing key is seated ([CC 3.3.6.4](#3.3.6.4)). It is how the row's signer is read as its person at the row ([CC 4.4.3.30](part_4_composition_governance.md#4.4.3.30)).

Every consent row of a party for a given key names in `refs.prev` that party's latest earlier consent row for that key, among its grants, revocations and their withdrawals. The series is the person's, not the key's, and its first row names none. That is how a grant names the revocation it follows. Where a party's standing revocations are concurrent, a grant names one in `prev` and the others in `refs.also` under the role `cites`, so each is in its causal past. A grant that does not have every revocation and withdrawal of its party in its causal past undoes none of them.

**Composition pattern (the common case)**:

```
1. Producer publishes a Contribution with subject_key_ids = [user_key]
2. User (or a delegates_to chain rooted at user) emits a bare scores on
   consent:state:granted against the producer's Contribution, carrying
   scope: [retain, share, analyze] as a member of that row's envelope
3. Later: user issues withdraws against the producer's Contribution
   (admitted under CC 2.4.1.1 rule 2 — subject revocation)
4. Substrate watcher (per CC 4.4.3.27) starts the deletion clock if producer
   committed consent:deletion_sla:{days} at publication
5. Producer withdraws, supersedes or hard-deletes the row within the window (D1 below) OR
   substrate emits hard_case:deletion_window_breach as evidence (D2 below)
```

No new attestation_type ([CC 2.4](part_2_the_grammar.md#2.4)).

##### Deletion-window breach — the network's own signal (normative)

`deletion_window` is a signed, signed-byte-invariant temporal upper bound on the envelope ([CC 2.1](part_2_the_grammar.md#2.1)) — a producer's commitment, at publication, to delete on revocation within a stated time. It and `consent:deletion_sla:{days}` are one mechanism — the member carries the commitment, the row attests it — with one breach token (D2). These four rules make the network raise the signal it promises, with no new vocabulary and no new wire surface.

- **D1 — The evidence of deletion is the absence, not a new artifact.** A producer has shown deletion **iff**, before the deadline, the row was **withdrawn, superseded, or hard-deleted** ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). That shows the row stops being served, never that a retained copy of its bytes was erased. CC **declines** a distinct affirmative `deletion_proof` artifact. The three structural composers already leave an auditable, replay-checkable trace, whereas a fourth artifact would be a *claim about* deletion that a producer could emit while retaining the bytes — the weaker evidence, at the cost of new vocabulary. Where a producer wants an affirmative record it emits the existing `consent:deletion_complete` above; that emission is evidence **toward** D1 and never a substitute for it. Breach is therefore: the window passed **and** the row is still present with none of the three composers from its producer against it. A subject's own `withdraws` starts the window ([CC 4.4.3.27](part_4_composition_governance.md#4.4.3.27)) and leaves the producer's duty to delete standing ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).
- **D2 — The breach signal is `hard_case:deletion_window_breach`** ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)), emitted once, by the substrate at whose door the breached row first entered ([CC 4.5.13](part_4_composition_governance.md#4.5.13): one emitter; a node's report under `infra:attest`, by the rule of [CC 3.4.7](#3.4.7)). It is emitted against the breaching producer and names the breached row, the deadline and the observation time. Every node that holds the breached row reads the breach from the row and the clock, whether or not the record reaches it. A sweep feeding the classifier MUST be **replay-idempotent**: re-running it MUST NOT double-emit for the same breached row.
- **D3 — It is EVIDENCE, never a verdict (MUST NOT).** The signal MUST NOT be emitted under `slashing:*` and MUST NOT stand as sole evidence for a slashing outcome. The network raises a breach *signal*; it does not pass sentence. Consequences — slashing verdicts, de-admission decisions by other nodes — remain acts of the `slash` duty-holder ([CC 4.5.5](part_4_composition_governance.md#4.5.5)) or of each node, on the same evidence floor as [CC 3.1.6](part_3_the_namespace.md#3.1.6) and [CC 3.4.14](part_3_the_namespace.md#3.4.14) R5. The substrate observes and emits; the duty-holder adjudicates.
- **D4 — Local tier, self-scoped at mint.** The signal is minted **local-tier**, self-scoped to the observing node's own record, and is eligible for promotion under the ordinary consent-projection rules ([CC 5.3.2.6](part_5_transport_substrate.md#5.3.2.6)). It travels the same consent-governed planes as every other observation; there is no privileged channel for a breach.

### 3.3.2 `subject_kind` — Governance subject_kinds

This entry holds two Contribution subject_kinds for governance over multimedia content: `takedown_notice` and `key_grant`. Among other things, it states the shape of each on the wire, the closed sets that shape uses and the rules of the `key_grant` family. Both are **Contribution subject_kinds** riding the existing 1+4 wire format ([CC 2.4](part_2_the_grammar.md#2.4)) with `scores` as the attestation type. The `subject_kind` discriminator carries the wire-format slot. Every row carries a registered dimension ([CC 2.4](part_2_the_grammar.md#2.4) gate). So a notice rides `takedown_notice:{basis}:v1` ([CC 3.1.1](#3.1.1)) and a key wrap rides `key_grant:{axis}:v1` ([CC 3.1.3](#3.1.3)). `takedown_notice` serves non-maleficence (lawful removal of harmful content). `key_grant` serves justice (auditable, gradient-disciplined access to restricted content).

##### `takedown_notice`

A `takedown_notice` is a signed wire artifact carrying a legal takedown request.

**The field shape is locked here.**

```
takedown_notice {
  content_sha256: bytes32 // SHA-256, a byte string per CC 2.6.1.2
  content_holder_key_ids: [identity_ref,...] // peers known to hold the bytes
  claimant_key_id: identity_ref // the federation_keys row issuing the notice; absent on a steward purge
  legal_basis: LegalBasis // closed-set enum per below
  jurisdiction: string // ISO 3166-1 alpha-2 + optional sub-division
  good_faith_statement: string // claimant's good-faith assertion text
  claim_text: string // the substantive claim being made
  evidence_refs: [hash_digest,...] // backing material, by content hash (CC 2.6.1.4)
  perceptual_hash: Option<PerceptualHash> // optional; PDQ / PhotoDNA / etc.
  counter_notice_channel: Option<URI> // where counter-notices may be filed
  asserted_at: uint // POSIX milliseconds per CC 2.6.2
  expires_at: Option<uint> // optional auto-expiry; milliseconds per CC 2.6.2
  // and refs, cohort_scope and the logical names of CC 2.6.1.4 (takedown-notice)
}
```

**The legal basis is a closed set.** `LegalBasis` is the closed-set enum of the table below.

**The PascalCase name is the spec-level variant name; the wire string is what is serialized.** This is the same two-column discipline as `wrap_algorithm` below, for the same reason. A variant name is for reading, and a wire string is for byte comparison.

| `LegalBasis` (variant) | wire string (normative) | Source regime | Discipline |
|---|---|---|---|
| `Dmca512` | `dmca512` | US 17 USC §512 | Expeditious-with-counter-notice (10-day withhold window, [CC 4.5.3](part_4_composition_governance.md#4.5.3)) |
| `DsaArticle16` | `dsa_article16` | EU Digital Services Act Article 16 | Expeditious-with-counter-notice (Article 17 statement of reasons; Articles 20–21 redress) |
| `TvecTerrorist` | `tvec_terrorist` | EU Terrorist Content Regulation 2021/784 | **Immediate** (removal within one hour of a removal order, Art. 3(3)) |
| `NcmecCsam` | `ncmec_csam` | US 18 USC §2258A (NCMEC) | Immediate removal as this Part's discipline; the reporting law itself requires report and preservation |
| `GifctCip` | `gifct_cip` | GIFCT Content Incident Protocol | **Immediate** (within-hours coordinated response) |
| `CommunityStandards` | `community_standards` | Operator-defined community standards | Expeditious-with-counter-notice (30-day withhold window, [CC 4.5.3](part_4_composition_governance.md#4.5.3)) |
| `PerceptualHashCsam` | `perceptual_hash_csam` | Hash-match against CSAM clearinghouse (PhotoDNA / Arachnid / etc.) | **Immediate** (substrate-protective) |
| `OsaIllegalContent` | `osa_illegal_content` | UK Online Safety Act illegal-content category | Expeditious-with-counter-notice (14-day withhold window, [CC 4.5.3](part_4_composition_governance.md#4.5.3)) |
| `AvmsdAgeInappropriate` | `avmsd_age_inappropriate` | EU AVMSD age-inappropriate flagging | Compose with `age_assurance:*` gate; not immediate removal |
| `CourtOrder` | `court_order` | Court-ordered removal (any jurisdiction) | **Immediate** (subject to court's stated timeline) |
| `StewardPurge` | `steward_purge` | Trust-root moderation of its own canonical ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) | **Cosigned** under the root's `consensus_protocol` ([CC 2.4](part_2_the_grammar.md#2.4) rule 0); `content_sha256` is the **selection digest**: SHA-256 over the set of `"plane:id"` strings naming every purged record, derived included, its preimage's encoding an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12); [CC 8.11.19](part_8_appendices.md#8.11.19) is the earlier form) — a record is named by its plane identifier (`attestation_id`, `trace_id`, bytes by their sha256), **never by content** — so a second implementation derives the same digest; `content_holder_key_ids` is `[]`; an OPTIONAL `selection_counts` member `{table: count}` lets the door refuse a selection whose live count drifted from the authorised one (`purge_selection_count_mismatch`); `evidence_refs` → the dry-run ledger. The notice **is a Contribution** — admitted and replicated as every `takedown_notice` is, so it has an `attestation_id` the tombstones cite and a `reconsideration:{grounds}` can target ([CC 4.5.5](part_4_composition_governance.md#4.5.5)) — **and** it travels inside the tombstone bundle (notice, whole cosignature set, record ids; never content) so a receiver that has not yet folded it re-verifies against its own held root and re-derives the digest |

**Fast-path coordination**: see [CC 4.5.3](part_4_composition_governance.md#4.5.3) for the operator-coordination protocol around immediate-eviction cases (TVEC 1-hour / GIFCT CIP / NCMEC / PerceptualHashCsam / CourtOrder).

##### `key_grant`

A `key_grant` is wrapped Data-Encryption-Key (DEK) delivery for restricted content. A wrap is one `scores` row on `key_grant:{axis}:v1` ([CC 3.1.3](#3.1.3) registry row) and has no struct of its own. Its members are the envelope's, listed once under **Key wraps ride the base** below:

- `axis`;
- the axis identity (`at_rest_sha256` and `owner_key_id` on `content`; `community_key_id`, `minter_key_id` and `epoch` on `epoch`; `stream_id`, `epoch` and `owner_key_id` on `stream`);
- the target alias the row's `cohort_scope` uses (`family_key_id`, or `community_id`);
- `wrap_algorithm` and `wrapped_dek`.

The recipient is `attested_key_id`. The sealer is `attesting_key_id`. A rotation is a new row under a new axis identity, never an edit of an old one.

Where `wrap_algorithm` is:

| `wrap_algorithm` (variant) | wire string (normative) | Algorithm |
|---|---|---|
| `X25519AesGcmHkdfSha256` | `hpke_rfc9180_base_x25519_aes_gcm` | HPKE RFC 9180 base-mode shape; X25519 KEM + HKDF-SHA-256 KDF + AES-256-GCM AEAD. **v1**: no DEK is wrapped with it ([CC 5.1](part_5_transport_substrate.md#5.1)). |
| `X25519MlKem768Aes256GcmHkdfSha256` | `x25519_mlkem768_aes256_gcm_hkdf_sha256` | Hybrid X25519 + **ML-KEM-768** (FIPS 203) KEM + HKDF-SHA-256 + AES-256-GCM. **v2 — MANDATORY for every wrapped DEK** ([CC 5.1](part_5_transport_substrate.md#5.1)). A hyphenated spelling of this name is not byte-equal to this string and is a non-conformant alias, not a match. |

**The `wrap_algorithm` *wire string* (serialized value) is normative for cross-impl decode.** A producer, the substrate, and every consumer MUST serialize/deserialize the exact string above. A mismatch silently fails grant decode (same hazard class as the [CC 5.3.3.1](part_5_transport_substrate.md#5.3.3.1) STREAM-nonce `epoch` encoding). Both rows above are the frozen snake_case forms. A case-, separator- or ordering-variant of either (`x25519-mlkem768-aes256-gcm-hkdf-sha256` and its kin) is an **unknown** `wrap_algorithm` under the fail-secure decode rule below, never a normalizable alias. A consumer MUST NOT normalize case, separators or ordering before comparison, per the [CC 5.1](part_5_transport_substrate.md#5.1) one-construction-one-identifier rule.

**Crypto-agility headroom.** A further `wrap_algorithm` is added only as a key-exchange suite in force ([CC 2.6.1.13](part_2_the_grammar.md#2.6.1.13)). It is a new variant and wire string, with no change to existing grants.

**Fail-secure decode.** A consumer MUST refuse, and not hold, a wrap whose `wrap_algorithm` is not a key-exchange suite in force for it or not implemented by it ([CC 2.6.1.13](part_2_the_grammar.md#2.6.1.13)). It MUST read `wrap_algorithm` on every path that installs a wrap, and an unknown string is refused as a suite not in force. That is what makes an addition safe: a consumer refuses a wrap it cannot decode rather than mis-decoding it.

**Variant name vs wire string — one answer for every CC 3.3.2 closed set (normative).** Each closed set in this section (`LegalBasis`, `WrapAlgorithm`) has **two** spellings and they are not interchangeable.

- The **PascalCase variant name** is a spec-and-pseudocode label. It names the row and never appears on the wire. So a payload sketch written `legal_basis: CourtOrder` denotes the row, not the bytes.
- The **wire string** is lowercase-ASCII `snake_case`, is the serialized value, and satisfies the [CC 5.1](part_5_transport_substrate.md#5.1) identifier class rule. A producer, the substrate and every consumer MUST serialize and match **exactly these bytes**, and MUST NOT normalize case, separators or ordering before comparison.

Where the two readings could diverge, the wire-string column governs. Where a future row is added, its wire string is derived the same way the rows above are (PascalCase word boundaries → `_`, lowercased, digits staying attached to the token they qualify). That string is pinned in the table rather than recomputed by an implementation.

**Why this is pinned rather than left to convention.** The closed sets are decoded **fail-secure**: an unrecognized value is rejected, never guessed. That is the right default. It is also why a spelling ambiguity here is a safety defect rather than a cosmetic one. A peer that reads `NcmecCsam` where its counterpart wrote `ncmec_csam` does not degrade, it **drops the removal notice**. The notices most likely to be dropped are exactly the immediate-eviction ones (`ncmec_csam`, `perceptual_hash_csam`, `tvec_terrorist`, `gifct_cip`, `court_order`). One spelling, byte-compared, is the whole mitigation.

**Key wraps ride the base: one `scores` row per recipient on `key_grant:{axis}:v1` (normative; registry row at [CC 3.1.3](part_3_the_namespace.md#3.1.3)).** What replicates the wraps of a self, family, community or stream key between nodes is not a separate row type. It is one `scores` row **per recipient**. Its dimension is `key_grant:{axis}:v1` with `{axis}` ∈ `content` \| `epoch` \| `stream` (closed).

*The sealer and the recipient.* `attesting_key_id` is the sealer. On the `content` and `stream` axes the sealer is a key that speaks for the blob's or stream's owner. On the `epoch` axis the sealer is the minter, which MUST be an active member occurrence at `asserted_at`. `attested_key_id` is the recipient occurrence.

*What the envelope carries.* The envelope carries the key's identity and the wrap — the envelope members `axis`, `at_rest_sha256`, `owner_key_id`, `community_key_id`, `minter_key_id`, `epoch`, `stream_id`, `wrap_algorithm`, `wrapped_dek`, each present only on the axis that uses it. The key's identity is `(at_rest_sha256, cohort_scope, owner_key_id)` for `content`, `(community_key_id, minter_key_id, epoch)` for `epoch`, `(stream_id, epoch)` for `stream`. The wrap is `wrap_algorithm` (v2 only) and `wrapped_dek`.

Four family rules apply, and two of them override a default that would otherwise be a trap.

**Union by identity, and the precedence key is the row's, not the triple's:** the identity of a wrap is `(dimension, attesting_key_id, attested_key_id, axis identity)`. The [CC 2](part_2_the_grammar.md) latest-wins / dedup key `(attester, dimension, attested)` MUST NOT be applied to this family. One recipient holds wraps for many blobs and epochs from one sealer, and latest-wins over the bare triple would retire every earlier key. Rows with distinct axis identities coexist. A re-emitted wrap with the same identity is idempotent. A wrap once admitted is never removed by a later one.

**The digest is a member, never a citation:** `at_rest_sha256` names the blob in the envelope and is NOT placed in `evidence_refs[]`. Otherwise the [CC 2.3](part_2_the_grammar.md#2.3) bytes-plane fold would read a key wrap as a content binding (the same trap [CC 3.1.3.3](part_3_the_namespace.md#3.1.3.3) rule 3 closes for holding claims).

**Never withdrawn:** a `withdraws` or `recants` naming a `key_grant` row concludes nothing; once shared, always shared at the wire layer, and forward secrecy is by rotation ([CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22), [CC 5.1](part_5_transport_substrate.md#5.1)).

**Audience by the one rule:** the row is placed at the content's scope and reaches the recipient's node because the row *refers to* it ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)). The key follows the bytes to exactly the device it is for, which is the point. A device merely named in a wrap is not thereby delivered anything else.

A wrap is not a grant of authority and is never read as one. Admission of the *content* it opens is governed by the cohort roster, and issuance authority by [CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3).

There is no multi-wrap set. A `key_grant:{axis}:v1` row carries one wrap for one recipient, and there is no carrier class ([CC 2.4](part_2_the_grammar.md#2.4)).

**Rotation after a recipient compromise**: when a publisher rotates the keys a compromised recipient held, it re-seals under fresh keys and emits **new `key_grant:{axis}:v1` rows for the remaining recipients**. Each new row is under a new axis identity (a re-sealed blob's `at_rest_sha256`, a new epoch), with `rotation_chain` naming the prior rows for the pair as a trail. No row supersedes or removes the prior wrap. The compromised recipient is simply absent from the new rows. This rotation is never a `withdraws` against the prior row: `withdraws` is how a holder retracts its own holding claim ([CC 3.1.3.3](#3.1.3.3) rule 4), and a `withdraws` naming a `key_grant` row concludes nothing, as stated above.

### 3.3.3 `subject_kind-subject` — `location_proof` subject_kind

The wire-format primitive for a subject's rough-location declaration, a row of `location_proof:v1` ([CC 3.1.3](#3.1.3)). Required for admission to `cohort_subkind: geographic` communities ([CC 3.2](#3.2)); MAY be used independently as a stand-alone disclosure. Its design is an autonomy commitment: belonging to a place is opt-in, and the disclosure is bounded to rough by the wire format itself.

```
// Logical names of CC 2.6.1.4 (location-proof); instants are POSIX milliseconds.
location_proof {
  author: identity_ref // the asserting party; author, iss and
    // sub are the subject
  cell_id: string // H3 cell, lowercase hex per CC 2.6.6
  cell_resolution: u8 // MUST be ≤ 7 per CC 2.6.6.1
  asserted_at: ms_time
  valid_until: Option<ms_time> // absent = indefinite (but consumer
    // policy SHOULD treat as stale
    // after 30 days for liveness)
  attestation_evidence: Option<bstr> // optional hardware-attested
    // location claim from ciris-keyring
    // (TPM / Secure Enclave), minted blind;
    // absent for software-only / self-asserted
}
```

**Substrate does NOT verify location truth.** No GPS oracle exists at this layer; the substrate cannot independently confirm that a key in Austin actually emitted from Austin. The truth-grounding is consumer-side:

- The community's `consensus_protocol` admission decides whether to accept the claim (e.g., `majority` of existing Austin members vote to admit, presumably because they have out-of-band evidence the candidate really is in Austin)
- The `attestation_evidence` field MAY carry hardware-attested location data (e.g., a TPM-signed GNSS fix from a known-good device) for higher-assurance communities
- Repeat offenders (claim-Austin-then-emit-from-Tokyo) get caught by consumer-side detection (LensCore composition; not substrate-side gate)

**Rough-only is wire-format-enforced.** Per [CC 2.6.6.1](part_2_the_grammar.md#2.6.6.1): `cell_resolution ≤ 7`. Producers attempting finer resolution have admission rejected; substrate emits `hard_case:location_proof_resolution_violation` ([CC 3.4.2](part_3_the_namespace.md#3.4.2)).

**The row (normative).** A `location_proof:v1` row is authored by its subject, and its `sub` is the subject. `cell_id` is 15 lower-case hexadecimal characters, and `cell_resolution` equals the resolution decoded from `cell_id`. `attestation_evidence` is minted blind ([CC 2.6.1.10](part_2_the_grammar.md#2.6.1.10)). An absent `valid_until` means the proof states no end, and the member is never written as null. Only its signer's `withdraws` ends it, and no proxy or delegate signs one.

**Typical cohort_scope**: `federation` (the disclosure IS the opt-in; non-private by design). Producers MAY scope to `community` with a specific `community_id` if they want the proof readable only by that community's members — but then they re-emit for each community they want admission to. Operator/UI choice.

**Lifecycle**:

- `asserted_at` + optional `valid_until` per envelope ([CC 2.1](part_2_the_grammar.md#2.1))
- `withdraws` against a `location_proof` evicts forward visibility (consumer policy treats the subject as "no current location proof" for community admission purposes from withdrawal-time forward)
- A withdrawn `location_proof` leaves a tombstone in the audit chain, never the cell ([CC 4.5.9](part_4_composition_governance.md#4.5.9)); a withdrawal reaches forward only ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), so leaving doesn't undo a disclosure already made

**Composition with `consent_record`**: a subject who wants to withdraw their location_proof AND compel deletion from substrate may emit a `consent_record` ([CC 3.3.5](#3.3.5)) with `stance: revoked` + `scope: [retain, share]` against the location_proof Contribution. The substrate-side consent SLA watcher clocks producer compliance. Note: this is the consent-revocation surface, distinct from the structural withdraws-forward-only semantic above.

### 3.3.4 `family-subject` — `family` subject_kind

This entry says what a `family` is on the wire, how a member is added or removed and how the family's `consensus_protocol` is amended. It also says how a change short of signatures is held, over which head a roster event is counted, where a node takes a group's past from and what the substrate emits on a family event. A household is given as an instance.

A `family` is a **group of trusted nodes** — each node being a distinct identity (which itself may have multiple `identity_occurrence`s per CC 3.3.6). Families are the wire-format primitive for `cohort_scope: family` visibility scoping. The integrity guarantee they encode is intimacy. Content scoped to a family is admitted into substrate, sealed under a fresh per-write DEK wrapped to the family's members ([CC 4.4.3.16](part_4_composition_governance.md#4.4.3.16)), and delivered to all current members. It never emits a holding claim to non-members ([CC 5.2](part_5_transport_substrate.md#5.2)), so the federation cannot even discover the content exists.

**More than one family.** One identity MAY belong to multiple families. Each family has its own membership roster, and its content DEKs are wrapped to that roster.

**A group's id is derived from its founding (normative).** The id of a family, a community or an affiliation is chosen by nobody. It is `group-` followed by the base64url, without padding, of a SHA-256 digest. The digest is over the deterministic encoding of `["CEG-group/2", group_kind, first_members, founded_at, nonce]` ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). `first_members` is the key of every member the first version lists, as a set. `nonce` is 32 fresh random bytes that the first version carries and no later version does. It keeps a party that guesses those members from learning that the group exists.

A first version is the version that names no head. A first version whose `group` is not the id derived from its own members is Invalid, `group_id_not_of_founding`. A later version is judged by its descent from a first version the reader holds, and it waits while that one is not held ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). Two first versions under one id are the same members' two records, and they wait as tips. A reader that has acknowledged neither reads no roster from them.

The form tells a group from a key. A key's identity reference is a thumbprint URI, and a group's id is never one. A group's name is its `name`: human-readable, not unique and never an id. The name of a root's lineage is no group id either ([CC 3.2](part_3_the_namespace.md#3.2) T5).

```
// Logical names of CC 2.6.1.4 (group-roster); instants are POSIX milliseconds (CC 2.6.2).
family {
  family_key_id: group_ref // the family's id, derived from its first version; nobody chooses it
  family_name: string // human-readable; non-unique
  members: [
    {
      key_id: identity_ref // member identity_key (NOT occurrence_key)
      joined_at: ms_time
      role: Option<MemberRole> // founder | officer | member; absent, never null
    },...
  ]
  founded_at: ms_time
  nonce: bytes32 // on the first version only; the id covers it
  consensus_protocol: ConsensusProtocol // REQUIRED — see below
  consensus_protocol_entrenched: bool // if true, consensus_protocol may not be
    // amended even via the protocol's own rules;
    // replacement requires out-of-band ceremony
    // (CC 3.3.4, the amendment rule below)
  // and group_kind, version, mls, refs and asserted_at, as CC 2.6.1.4 lists them
}
```

**MemberRole** (open vocab; canonical kinds):

| value | meaning |
|-----------|----------------------------------------------------------------------|
| founder | Bootstrapping signer (recorded at founded_at). In a room the value records a fact and confers nothing ([CC 4.5.4](part_4_composition_governance.md#4.5.4)) |
| member | Standard member; rights per consensus_protocol |
| officer | An affiliation's deciding seat: a voice in every counted act of the affiliation under its declared protocol ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)) |

**`ConsensusProtocol` — a closed vocabulary of five kinds**. The family's chosen consensus mechanism for membership changes. It is locked at family creation. Changes ride the protocol's own rules (meta-amendment shape parallel to [CC 4.5.1.2](part_4_composition_governance.md#4.5.1.2)) UNLESS `consensus_protocol_entrenched == true`, in which case replacement requires an out-of-band ceremony.

The `ConsensusProtocol` kinds are the five below ([CC 4.5.13](part_4_composition_governance.md#4.5.13)), and no other:

| kind | Semantic |
|---|---|
| `founder_only` | **A family's and a publication's protocol, not a community's** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). Founders are the sole admission authority — a founder **active at the instant of the act** ([CC 3.1.3.2](#3.1.3.2)): a founder who has resigned holds no admission authority and cannot re-seat itself alone; new members proposed-and-admitted by any active founder. Suits private households / small trust circles. |
| `unanimous` | Every current member must sign the admission Contribution. For a **removal**, every member other than the target signs *and* those signers are a strict majority of the roster ([CC 3.1.3.2](#3.1.3.2), the two readings the model fixes): a two-member group therefore removes nobody by this door, and resignation is the exit. Suits very small high-trust groups. |
| `majority` | > 50% of the members at the roster head the row names must sign. Suits medium groups where blocking-minority concerns matter. A family MAY entrench it with `consensus_protocol_entrenched: true`. |
| `quorum:{m}/{n}` | Any `m` members must sign, `m` an absolute count ([CC 4.4.3.18](part_4_composition_governance.md#4.4.3.18)); `n` is documentary — the roster size at adoption, never recomputed against the live roster. The entrenched exemplar is the canonical `infrastructure` community of [CC 3.2](#3.2), whose founders sign under `quorum:2/3` with `consensus_protocol_entrenched: true`. |
| `weighted:{rubric}` | The sum of the signing members' weights must reach a threshold. Each weight and the threshold is a whole number carried on the group's signed record, so every node computes the same sum. Suits formal organisations with weighted voting. |

The kinds are published as typed rows beside the governance policy table ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). Each row gives the set that is counted and the rule the count must meet. The build names the kinds under which one voice of the group admits, and `founder_only` is the only one.

**Membership-change ceremony** (any addition or removal of a member):

1. **Addition** rides the widening plane of [CC 3.1.3.2](#3.1.3.2), never a supersede. An active member (under `founder_only`, an active founder) emits a `membership:proposal` to the joiner's key. The joiner answers with its own `membership:acceptance`. A `membership:widening` cosigned under the CURRENT family's `consensus_protocol` seats the joiner. A time-boxed guest is a widening with `valid_until`, and the seat lapses at that instant. A `family` Contribution that supersedes the current one may change metadata or drop members and never adds one. **Removal** is a `membership:removal` cosigned under the current protocol, or the member's own `membership:resignation`. A counted removal names one member. The member removed is not counted over and is no voice, and a removal that names more than one member concludes nothing.

2. Substrate gates the widening or removal per the CURRENT family's `consensus_protocol`:
   - Counts signatures on the row (via the `consensus_protocol` rule)
   - If the rule is satisfied, admit and emit hard_case:family_membership_change
   - If not, and the shortfall of voices is the door's **only** refusal, the node holds the event's voices and counts nothing. A voice is a statement of the event itself, under the event's own family and row id ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). No other row stands for a held event, and no row names a proposer. The hold lasts for a **hold window the group sets** on its own signed record (absent, the standing class of the governance table, 259 200 s; never under that class, [CC 4.5.13](part_4_composition_governance.md#4.5.13)).
   - **Counting the window.** Each node counts the window from the instant it first held a voice of the event, its own receipt ([CC 4.5.13](part_4_composition_governance.md#4.5.13), the processor's state). At the window's end that node drops the voices it holds for the event, so no change short of its count stays held forever.
   - **Expiry is no verdict.** A node's expiry decides only what that node keeps. It refuses nothing and marks nothing. Voices that arrive again start a fresh window on that node, and an event that arrives carrying its full count is admitted.
   - **Other checks.** An event that fails a check decidable from the row itself, or from the row and the target it names, is Invalid or refused by name, as it would be with no hold. Any other check it fails leaves it held, concluding nothing.
   - **Who is served.** While the change is held, its voices are served to the members who were active at the roster head the event names and are members still, and to no one else. A member sees who has signed so far. A member removed since is served nothing. Neither the invitee of a held addition nor anyone outside the group is served the held change or sees who has signed it.
   - **No recall.** A member that has signed cannot recall its voice: a voice already sent is never withdrawn ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).
   - **One act.** Two nodes that collect different sufficient sets of signatures land the same act: it is named by its row id, which covers no signature, and cosignatures are counted by signer. A second sufficient set for an act already admitted settles as held, and a retraction of the act takes effect on every node that holds it.
   - **Reach.** The hold applies to every counted row short of its count: a root grant, a duty conferral, a licence, a counted admission and a roster version. It does not apply to the self-roster door, whose proposals and window are its own ([CC 3.3.6.4](#3.3.6.4)).

3. On admission of an ADD: each blob owner's own substrate, as the blob's sealer, emits retroactive `key_grant`s wrapping that owner's `cohort_scope: family` content DEKs to the new member's live occurrence encryption keys, one `key_grant:content:v1` row per recipient ([CC 3.3.2](part_3_the_namespace.md#3.3.2)). No other member's substrate wraps them.

4. On admission of a REMOVE: per [CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22) the removed member retains existing key_grants (cannot retroactively un-share); the substrate stops wrapping new key_grants to them on subsequent family-scoped Contributions.

**A roster event is counted at the head it names (normative).** A widening or removal names the roster head it extends, and its signers are counted over the members at that head. A counted widening and a counted removal are each a version of the roster's lineage ([CC 2.7.8](part_2_the_grammar.md#2.7.8)): each names the head it extends and is the head for every row after it. A resignation is an end that names the head it acts from and is no head itself, and the next counted version lists that member out. A counted widening, removal or roster version names in `refs.also.cites` every resignation its signers hold. From that row on, the resigner is out of the members that are counted. Its signed instant decides no one's standing, and neither does the instant the event reached a node. A removal or a resignation binds by causal past ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). A removed key's row counts where the removal has it among its ancestors. A row of that key concurrent with the removal counts at its own head and is not in force from the removal's head on. A node that has acknowledged a newer head holds a line from below that head void, however many rows it has. For that node a sibling of the acknowledged head is void too, since it names an older head outside that head's past ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). A node with no acknowledgement of its own reads the roster as the fold of the tips ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). So keys that once met the count of an old head list nobody that head did not list. Against a node with no acknowledgement of its own they can unlist members, for good. A lineage with Receipts answers that ([CC 3.2](#3.2) T6), and each node's own trust decides whose Transparency Services count.

**A resignation (normative).** A `membership:resignation` is the leaving member's own row, and its leaf says what it is, whoever else has signed anything. A resignation that no key of the member it names signed is refused `resignation_not_by_member`. A resignation that names a head at which that member holds no seat is refused `resignation_not_a_member_at_head`. A roster version voiced alone by the member it drops is no resignation and concludes nothing. An end of a seat is read twice. Counts read the lineage. A node that holds a member's end of a seat wraps no key to that member and serves that member no row of the room. It rotates the key, and it waits for no counted row ([CC 2.7.8](part_2_the_grammar.md#2.7.8), [CC 5.1](part_5_transport_substrate.md#5.1)). The wrap set need not equal the counted roster: it may lack a resigner that no counted row has cited, and it may hold a newcomer whose admission the tips' fold seats ([CC 2.7.8](part_2_the_grammar.md#2.7.8)).

**The last member, and dissolution (normative).** A resignation is never refused for leaving the group empty. A group is dissolved at a node when every member at the heads the node holds has an end of their seat that the node holds. That dissolution needs no signer ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)). At several tips, dissolution is read over the folded roster ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). Where the last member resigns, the group is dissolved from that row's head, and no further row is needed. The members MAY dissolve a group by a terminal roster version that carries `dissolved_at` and changes nothing else. That version is counted under the group's `consensus_protocol` over the members at the head it names ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), and no version follows it. Each dissolution reads as the `withdraws` of the group's record from that head, and what stands afterwards is what [CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12) says stands. A proposal to a dissolved group is held, `group_dissolved`.

**A node does not rebuild a group's past from old signatures.** The state of a roster is known when a node is admitted to it. A node new to the group, or one with no acknowledged head of its own, takes the group's past from a current member, who vouches for it under their own signature. That member is one the node already knows, the member whose proposal a newcomer accepted or, for a person's further device, a device of theirs already in the group. Events inside a vouched past are held on that vouch; anything else signed by someone who has left is bound as above.

**Consensus-protocol amendment**:

```
A family Contribution that supersedes the current family Contribution AND
changes the consensus_protocol field counts ONLY IF:
  (a) consensus_protocol_entrenched == false, AND
  (b) the CURRENT protocol's rule is satisfied on the amendment Contribution

If consensus_protocol_entrenched == true, the amendment concludes
nothing. Protocol replacement requires an out-of-band ceremony
(documented per family).
```

**Substrate emissions on family events**:
- `hard_case:family_membership_change` — member added or removed
- `hard_case:family_consensus_protocol_change` — consensus_protocol amended (only when `consensus_protocol_entrenched == false`)
- `hard_case:family_consensus_protocol_violation` — proposed amendment concludes nothing because rule not satisfied OR entrenched ([CC 3.4.2](#3.4.2))

All three are `hard_case` kinds emitted by the substrate under [CC 3.4.4](part_3_the_namespace.md#3.4.4).

**The accord's holders are no family record (normative).** The accord is the lineage of a genesis bundle ([CC 3.2](part_3_the_namespace.md#3.2) T5, [CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). Its holders are the bundle's `holders`, and a strict majority of the holders of the bundle in force decides ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). The bundle's `family_key_id` is the lineage's name. It is no group id, and no group is founded under it.

**Worked example — household with self-devices and family-devices**:

```
User Alice has:
  identity_key = alice_root_key

Alice's self (identity_occurrence members):
  - alice_phone_key      (device_class: phone)  -+
  - alice_laptop_key     (device_class: laptop)  | Each is an identity_occurrence
  - alice_work_laptop    (device_class: laptop)  | of alice_root_key per CC 3.3.6;
  - alice_homeserver_key (device_class: server) -+ content Alice keeps on her phone
                                                   is cohort_scope: self and reaches
                                                   her other devices via the at-rest
                                                   encryption flow.

Alice's agent: alice_agent_key, its own identity, owned by
  Alice by an owner-binding (never an occurrence of hers); within
  her self for delivery unless she excludes it (CC 4.4.3.19).

Alice's household (a family subject_kind instance):
  family_key_id: <the id derived from its founding>
  family_name: "Acme Household"
  members: [
    {key_id: alice_root_key, role: founder},  -+
    {key_id: bob_root_key, role: founder},     | Member entries are IDENTITY keys
    {key_id: living_room_tv, role: member},    | (NOT occurrence keys). Bob has his
    {key_id: kitchen_tablet, role: member},    | own self-collective; the TV and
    {key_id: hall_thermostat, role: member}   -+ kitchen tablet have their own
                                                 identity_keys (they don't belong
                                                 to any one person via identity_occurrence;
                                                 they're shared household nodes that the
                                                 family has admitted as members in their
                                                 own right).
  ]
  consensus_protocol: "founder_only" // either founder admits new members
  consensus_protocol_entrenched: false // founders can amend the protocol

When Alice's phone sends a family-scoped photo (e.g., dinner photo) at
cohort_scope: family + family_id: <that derived id>:
  - Substrate wraps the DEK to each member's live occurrence encryption keys, one key_grant:content:v1 row per recipient (CC 3.3.2); a member whose occurrence carries no ML-KEM-768 key is fail-secure excluded
  - Photo bytes reach Bob's devices, the TV, the kitchen tablet,
    the hall thermostat — every admitted family node
  - No holding claim leaves the family (CC 5.2); non-family peers
    cannot even discover the content exists
  - Alice's own laptop also receives the photo via the at-rest encryption
    flow at cohort_scope: self → identity_occurrence

When Bob's mom Carol visits and Bob wants to admit Carol to view
family photos for a week:
  - Bob, an active founder, emits a membership:proposal to carol_root
    (role: member, expires_at set)
  - Carol answers with her own membership:acceptance naming that
    proposal, signed on her phone — no one is seated without the
    joiner's acceptance, and a node gives none (CC 3.1.3.2)
  - a membership:widening seating {key_id: carol_root, role: member,
    valid_until: +7d} is cosigned under consensus_protocol "founder_only":
    Bob's signature as an active founder satisfies the protocol
  - each photo owner's substrate, as sealer, emits retroactive key_grants
    for its cohort_scope: family content to Carol's live occurrences
  - At valid_until the seat lapses; an earlier exit is a membership:removal
    under the protocol or Carol's own resignation. Either way Carol retains
    existing key_grants per CC 4.4.3.22; substrate stops wrapping new family
    content to her key
```

The example demonstrates the clean orthogonality: **`identity_occurrence` is for participants that ARE me** (across my devices; an agent binds its own identity, [CC 3.3.6](#3.3.6)). **`family` is for trusted nodes that compose with me** (other people's identities, shared household devices, multi-party collectives). Phone = self device; the shared living-room TV = family device. The two primitives compose without overlap.

### 3.3.5 `consent-subject` — `consent_record` subject_kind

The canonical envelope shape when consent is the primary subject of the Contribution itself (parallel to [`key_grant`](#key_grant) and [`takedown_notice`](#takedown_notice) — a ceremony-shape over the underlying primitive). Use cases: standalone partnership grants, DSAR-shape consent declarations, multi-party contracts, explicit consent ceremonies with locked field schemas.

**Both shapes admitted at the same gate**: subject-side consent MAY ride a bare `scores` on `consent:state:*` against any target Contribution (the common case, see [CC 3.3.1](#3.3.1) composition pattern), OR ride this `consent_record` subject_kind when an explicit ceremony envelope is wanted. Per the [CC 2.4](part_2_the_grammar.md#2.4) layering principle, bare `scores` is the primitive; `consent_record` is the ceremony UX shape over the primitive.

```
consent_record {
  subject_key_id: key_id // the subject declaring stance, or on a partnership half the partner, CC 4.4.3.20 (federation_keys
    // OR canonical-hash per CC 2.3.2)
  target_key_id: Option<identity_ref> // optional, absent and never null: producer/recipient for bilateral grants
  stance: ConsentStance // closed-set enum per below
  scope: [ConsentScope,...] // open vocab; see CC 3.3.1
  asserted_at: uint // POSIX milliseconds per CC 2.6.2
  valid_until: Option<uint> // POSIX milliseconds; absent = indefinite
  deletion_sla_days: Option<u32> // for revocations: producer obligation window
    // (composes with `consent:deletion_sla:{days}`)
  decay_protocol: Option<string> // optional: named multi-stage decay path
    // (e.g., "ciris-agent-90day")
  bilateral_pair_id: Option<string> // for bilateral grants: pairs subject + producer
    // Contributions via topical_relation:bilateral_pair
}
```

**ConsentStance** (closed-set):

| value | meaning |
|-----------|-------------------------------------------------------------------------|
| granted | Subject affirms; processing may proceed within scope and valid_until |
| revoked | Subject withdraws; producer must complete deletion within sla window (CC 3.3.1 D1) |
| expired | Substrate emission when valid_until passes without renewal |

**Admission rules.** A `consent_record` Contribution is admitted iff:
1. **Required fields present**: `subject_key_id`, `stance` (closed-set), `asserted_at` (an instant of CC 2.6.2). All others are optional per the envelope above; absent optionals ride the omit rule of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2).
2. **`stance` is a closed-set value** (`granted` / `revoked` / `expired`); **`expired` is substrate-emitted only** — a producer/subject MUST NOT assert `expired` (it is the substrate's `valid_until`-passed emission).
3. **Tier eligibility** per [CC 5.3.2.2](part_5_transport_substrate.md#5.3.2.2): a `stance: revoked` `consent_record` is **NOT local-tier-eligible** (it carries subject revocation authority over another party's content) — it goes federation-tier (hybrid-signed) or rides the CC 5.3.2.2 24-hour `local → federation` promotion. A `stance: granted` *self*-consent where the subject holds sole authority MAY be local-tier per [CC 5.3.2.5](part_5_transport_substrate.md#5.3.2.5).
4. **Composition with the [CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) `withdraws` gate**: a `stance: revoked` `consent_record` whose `subject_key_id` ∈ the target's `subject_key_ids[]` is admitted under CC 2.4.1.1 subject-revocation authority (rules 2–4). The substrate SHOULD record which rule admitted it (the CC 2.4.1.1 per-rule audit metadata). No producer co-signature and **no quorum** is required — single-subject authority suffices ([CC 4.4.3.29](part_4_composition_governance.md#4.4.3.29)).

It rides the same admission gate as a bare `scores` on `consent:state:*`; the `consent_record` form simply carries the locked payload schema instead of a free dimension.

**Bilateral pair pattern**:

```
1. Subject emits consent_record(subject_key_id: <the producer's key>, stance: granted,
   bilateral_pair_id: <fresh-uuid>) +
   scores on consent:partnership_grant:v1
2. Producer emits consent_record(subject_key_id: <the subject's key>,
   stance: granted, bilateral_pair_id: <same-uuid>) +
   scores on consent:partnership_accept:v1
3. topical_relation:bilateral_pair links the two Contributions
4. Consumer policy treats the partnership as ratified iff both halves present and live
   under the same bilateral_pair_id with stance: granted
```

The structural primitives close the bilateral shape — no new attestation_type, no new envelope field beyond `subject_key_ids` itself.

#### 3.3.5.1 `fair-exchange` — Optimistic fair exchange (worked example, no new primitive)

This worked example states the [CC 1.7](part_1_foundation.md#1.7) in-grammar claim as **normative**. The claim is that accountable ("optimistic") fair exchange — a digital good D traded for a settlement S, with adjudicated recourse — composes entirely from the existing 1+4 set plus the bilateral pair pattern above. The trustless, third-party-free atomic swap (HTLC-class) remains the [CC 1.7](part_1_foundation.md#1.7) standing falsification target; this pattern does **not** reach it. Offeror A and acceptor B exchange across a steward-bound escrow custodian E, with the always-present named-moderator / WA as the optimistic third party invoked only on dispute (WBD applied to exchange).

```
1. OFFER / ACCEPT — bilateral ratification (the CC 3.3.5 bilateral pair above,
   CC 2.3.2.4 consumer-policy ratification):
   A emits consent_record(subject_key_id: B, stance: granted, bilateral_pair_id: X)
     + scores on consent:partnership_grant:v1
   B emits consent_record(subject_key_id: A, stance: granted, bilateral_pair_id: X)
     + scores on consent:partnership_accept:v1
   topical_relation:bilateral_pair links the halves; ratified iff both present and live.

2. DIGITAL LEG — steward-bound escrow custodian (the CC 4.4.3.3 archive_custody
   precedent: a custodian holding per-epoch keys decoupled from the live roster):
   A authorizes E via delegates_to (CC 2.4.1.2) scoped to release-of-D.
   On confirmed S, E emits a key_grant (CC 3.3.2) to B — the release.

3. VALUE LEG — settlement (CC 3.3.10), off-stack on an external rail:
   a settlement attestation binds S to the ratified pair
     (settled_action_ref = the offer/accept Contribution).

4. DISPUTE — optimistic adjudication: absent dispute, parties + E complete
   unilaterally (the optimistic path); on dispute the named-moderator
   (CC 4.5.4) / WA (CC 4.3) adjudicates and a hard_case:* event records it.

5. DEFECTION — accountable recourse: non-delivery composes as a
   commitment_fulfillment (CC 3.1.9.2) shortfall; a proven_rogue
   slashing:{outcome} (CC 3.1.9.2) against staked standing (the CC 2.5 stake
   axis) follows on the slash duty-holder's verdict (CC 4.5.5).
```

**What this buys, and what it does not.** 1+4 buys **accountability, not atomicity**: a malicious or colluding escrow can still defect (after-the-fact redress is not prevention), and a revealed `key_grant` ([CC 3.3.2](#3.3.2)) is forward-only — it cannot be un-revealed. The residual bridges are the value leg ([CC 3.3.10](#3.3.10)) and physical delivery, neither fair-exchange-specific. No new attestation_type and no new envelope field — the [CC 1.7](part_1_foundation.md#1.7) 1+4 lockdown holds.

### 3.3.6 `identity` — `identity_occurrence` subject_kind

The wire-format primitive that lets one logical identity speak across multiple **trusted participants**: a person's devices (phone / laptop / server / embedded), or the keys of one agent's own identity. The `occurrence_id` envelope field ([CC 2.1](part_2_the_grammar.md#2.1)) names which occurrence emitted a Contribution; `identity_occurrence` is the **wire-format binding** that lets the substrate know `key_phone` and `key_laptop` both represent the same identity `key_identity`. This is the integrity foundation under self-scope: it is what makes "this is me, on another device" a cryptographic fact rather than a guess.

Without this primitive: `cohort_scope: self` content cannot reach the user's other devices — the substrate has no structural way to know which keys are co-self. With it: the at-rest encryption flow automatically wraps DEKs to the admitted occurrences that the allow lists of their nodes provide for ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)) when new content is admitted at `cohort_scope: self`.

```
// Logical sketch; members, types and presence are CC 2.6.1.4's identity-occurrence.
identity_occurrence {
  identity_key_id: identity-ref // root identity (the user's logical identity)
  occurrence_key_id: identity-ref // this participant's key, equal to the CWT sub
  device_class: DeviceClass // closed-set enum per below
  hardware_attestation: Option<bstr> // TPM / Secure Enclave / StrongBox / SGX
    // etc. attestation blob, as bytes; absent for software-only
  transport_destination: Option<TransportDestination> // Reticulum binding (below)
  encryption_pubkeys: Option<EncryptionPubkeys> // content-KEM keys (CC 3.3.6.1 below);
    // present ⇒ this occurrence is a v2 wrap target
  build_manifest_hash: Option<hash-digest> // the build this occurrence runs: the hash of
    // the pipeline-signed manifest (CC 3.1.2 provenance:build_manifest)
  refs: { head, also: { cites: [<row id>] } } // the self-roster head the signer
    // stood on; the provenance:build_manifest:{target} row, by row id
  asserted_at: uint // POSIX milliseconds per CC 2.6.2
  valid_until: Option<uint> // POSIX milliseconds; absent = indefinite
}
```

**The build an occurrence runs (normative).** An occurrence names the build it runs on its own row, by `build_manifest_hash` and `build_manifest_ref`. `build_manifest_hash` is the hash of the pipeline-signed manifest, a byte string ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)). `build_manifest_ref` is the row id of the `provenance:build_manifest:{target}` row that manifest is published in, named in `refs` under the also role `cites` ([CC 3.1.2](#3.1.2), [CC 2.6.1.3](part_2_the_grammar.md#2.6.1.3)). The occurrence supplies them at registration from its verifier's result. The occurrence waits for the provenance row it cites. It counts at a node only where that row is Rooted there and its manifest hash equals `build_manifest_hash`, and otherwise concludes nothing. **A row about a running occurrence resolves its version through the roster:** a reader takes the build from the occurrence row live at the claim's `asserted_at`, never from a version string the claim's producer asserts. A row with both members absent names no build.

**EncryptionPubkeys**:

| field | type | meaning |
|----------------------|-----------|----------------------------------------------------------------|
| x25519 | bstr, 32 bytes | classical KEM half — a FRESH content-KEM key (NOT the signing |
| | | key, NOT the transport x25519 below — see key-separation) |
| ml_kem_768 | bstr, 1184 bytes | PQC KEM half (FIPS 203, ML-KEM-768; exactly 1184 raw bytes — `ML_KEM_768_PUBKEY_LEN`) |

**TransportDestination**:

| field | type | meaning |
|---------------------------|-----------|-------------------------------------------------------|
| reticulum_x25519_pubkey | [u8; 32] | transport identity's encryption key |
| reticulum_ed25519_pubkey | [u8; 32] | transport identity's signing key |
| destination_hash | [u8; 16] | RNS destination hash; MUST derive from the two pubkeys |
| | | + app_name + aspects per the CC 3.3.6.3 algorithm |
| app_name | string | RNS destination app (e.g. "ciris.federation") |
| aspects | [string] | RNS aspects (ordered; part of the hash preimage) |

**DeviceClass** (closed-set):

| value | scope |
|------------|------------------------------------------------------------------|
| phone | Mobile device (iOS / Android / etc.); typically hardware-rooted |
| laptop | Personal computing device (macOS / Linux / Windows) |
| server | Always-on infrastructure node (home server, VPS, etc.) |
| embedded | IoT / hardware peripheral / signing dongle |
| agent | An AI agent's own key, under that agent's own identity only |
| service | Background service / scheduled job / API integration acting |
| | on the identity's behalf |

**Admission is roster maintenance.** An `identity_occurrence` row is signed by a live roster key of the identity (the genesis key or any admitted occurrence) and lands under the two-path policy of [CC 3.3.6.4](#3.3.6.4). It also carries the occurrence key's own statement over the same payload, its proof of possession, so no roster binds a key its signer does not hold. A row that lacks it waits for it ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)). Higher-assurance setups MAY layer requirements on `hardware_attestation` via consumer policy ([CC 4.5.12.3](part_4_composition_governance.md#4.5.12.3)).

**Revocation**: an eviction is a `withdraws` against the `identity_occurrence` row, proposed by a live roster key and landing under [CC 3.3.6.4](#3.3.6.4). No single occurrence evicts at once with no window: that unilateral configuration is one a thief wins in two steps. Once it lands the substrate stops wrapping new key_grants to the evicted key; DEKs delivered before it lands are out of scope per the [CC 4.4.3.22](part_4_composition_governance.md#4.4.3.22) forward-secrecy rule.

**Cardinality**: an identity MAY admit unbounded occurrences; the substrate carries no hard cap (operator policy MAY impose per-deployment limits). When a new occurrence is admitted, substrate emits `hard_case:identity_occurrence_added` ([CC 3.4.3](part_3_the_namespace.md#3.4.3)) so consumer policy can observe membership growth.

**Composition with a CEG-native agent**: an agent's occurrence binds the agent's own identity, and its owner authors it ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), [CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). An agent key never signs as its owner. An occurrence that places a `node` or `agent` key under a `user` or `accord_holder` identity, or the reverse, concludes nothing, `occurrence_mixes_person_and_machine`.

#### 3.3.6.1 `encryption_pubkeys` — the recipient content-encryption KEM binding

The [CC 5.2](part_5_transport_substrate.md#5.2) at-rest DEK cascade is **substrate-wraps-by-default**: the substrate generates the per-write DEK and wraps it to each active recipient. That wrap (`wrap_algorithm: v2`, CC 3.3.2) needs each recipient's **x25519 + ML-KEM-768 encryption** keys — but the federation directory's key registration carries only **signing** keys (Ed25519 + ML-DSA-65), and **ML-KEM cannot be derived from ML-DSA** (independent algorithms). So recipients must register encryption keys, and the substrate must resolve them by `key_id`. `encryption_pubkeys` is that binding.

**The binding rides `identity_occurrence`, exactly parallel to `transport_destination`.** It inherits the same four properties, already enforced, that an encryption-key binding requires:
1. **Self-certified** — admitted only when `attesting_key_id == identity_key_id` (or a current occurrence of it), so "these are identity K's encryption keys" is cryptographically proven, not trust-on-first-use. A spoofer cannot forge it.
2. **Composite-signed** ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)) — the binding itself is PQC-signed.
3. **Rotatable via `supersedes`** — a new `identity_occurrence` superseding the prior rotates the KEM keys **without touching the stable signing `key_id`** that anchors every attestation/grant. A compromised ML-KEM key rotates for forward secrecy; the signing identity is untouched. (Bundling these onto the signing key registration would couple two independent rotation lifecycles — the reason this is NOT a field on the key record.)
4. **Already cross-region replicated** — `identity_occurrence` is its own kind in the locked replication wire, so the encryption pubkeys propagate inside the occurrence envelope that already replicates — **no new replication kind, no Edge wire change**. A cross-region recipient's keys resolve wherever its occurrence has propagated. An occurrence travels to the audience its owner placed it at ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). Where that audience is `federation` it replicates in cleartext, as a signing key does.

**Key separation (normative — never reuse, and admission-enforced).** The `x25519` here is a **fresh content-KEM key**, distinct from BOTH (a) the occurrence's signing keys AND (b) the Reticulum transport x25519 in [CC 3.3.6.2](#3.3.6.2) `destination_hash = hash(x25519 ‖ ed25519)`. The transport x25519 of (b) is the *RET-link* transport key, classical-only — the federation seed never enters the transport layer, and the transport key never wraps content DEKs. Three key *purposes* — signing, RET-transport, content-KEM — are three distinct keypairs. Deriving the content-KEM x25519 from either of the others is a conformance violation (cross-protocol key reuse). **Admission check:** when an `identity_occurrence` carries BOTH `encryption_pubkeys` AND `transport_destination`, the substrate MUST **reject at admission** if `encryption_pubkeys.x25519` is the same 32 bytes as `transport_destination.reticulum_x25519_pubkey` — the one reuse case that is wire-checkable for free. Reuse of the *signing* key as KEM key is not byte-comparable on the wire — different algorithms — and remains a producer-side conformance obligation. The bindings of a private room ([CC 3.1.3.2](#3.1.3.2)) are a fourth purpose and take a fourth keypair, which is never the content-KEM pair. Its public key is `room_binding_xwing_pubkey`, a top-level member of the occurrence beside `encryption_pubkeys`: an X-Wing public key of exactly 1216 bytes. The reuse refusals read its halves, bytes 0..1184 and bytes 1184..1216. A half equal to either half of `encryption_pubkeys`, of `transit_xwing_pubkey` or of `onion_hop_xwing_pubkey` on the same row, or to the transport x25519, is refused. The token is `room_binding_ml_kem_768_reuse` for the first half and `room_binding_x25519_reuse` for the second. Where both halves repeat, the first half's name, `room_binding_ml_kem_768_reuse`, is the one given. The binding key is also never the `kem_xwing_pubkey` of a room key. No door compares those two, since the comparison would tie the room key to the identity, so that separation is the producer's.

**Forward-secrecy scope.** KEM-key rotation via `supersedes` bounds **future** exposure only: grants wrapped *after* rotation use the new key. Rotation does **nothing** for history. Every `key_grant` wrapped to the compromised key before the rotation persists at rest. The at-rest threat model ([CC 5.2](part_5_transport_substrate.md#5.2) disk-forensics / host-operator adversary) is *precisely* an adversary holding those old grant bytes. With the old private key that adversary decrypts every DEK ever wrapped to that key, and rotation does not revoke bytes the adversary already holds. **Recovering historical content after a KEM-key compromise requires DEK rotation + content re-encryption under the new DEK — which CEG does NOT mandate.** This is a named gap (the [CC 1.13.3](part_1_foundation.md#1.13.3) honesty discipline). Operators with a compromised-key event MUST treat all content whose DEKs were wrapped to that key as exposed, and MAY re-encrypt. The spec provides the mechanism (new DEK + new grants + `supersedes`) but no automatic trigger. Do not represent KEM rotation as recovering the confidentiality of content wrapped before it. A retirement does not recall a wrap: a wrap made under a suite before its retirement stays readable to whoever breaks every scheme of that suite ([CC 2.6.1.13](part_2_the_grammar.md#2.6.1.13)).

**These feed `wrap_algorithm: v2` directly.** `{x25519, ml_kem_768}` are precisely the recipient inputs to `x25519_mlkem768_aes256_gcm_hkdf_sha256` ([CC 3.3.2](#3.3.2)). A consumer/substrate resolving a recipient's wrap target reads the **current (non-superseded, within-`valid_until`) `identity_occurrence` for that `key_id` → its `encryption_pubkeys`**.

**Fail-secure conformance (the [CC 5.2](part_5_transport_substrate.md#5.2) tie-in).** Because CC 5.2 *mandates* v2 for at-rest encryption, a recipient whose current occurrence carries **no valid ML-KEM-768 key is fail-secure *excluded* from the grant**. The content stays encrypted and unreachable to that recipient; the substrate MUST NOT fall back to plaintext or to v1. To be an at-rest-encryption recipient, an identity MUST have an `identity_occurrence` carrying `encryption_pubkeys` that the sealer holds. (This also resolves the "`family` member named only by `key_id` with no occurrence" case: no presence ⇒ no wrap target ⇒ excluded. That is correct, since there would be nowhere to deliver/store the wrapped DEK for a member that never established a presence.)

**1+4 preserved** — `encryption_pubkeys` is one optional field-set on the existing `identity_occurrence` subject_kind ([CC 3.3](#3.3) mechanism; no new subject_kind, no new replication kind). Fifteenth path ([CC 1.7](part_1_foundation.md#1.7)) — the wire format expresses **its own at-rest-encryption key layer** (recipient KEM-key resolution for substrate-wraps) by composition.

#### 3.3.6.2 `transport-authenticated` — `transport_destination` — the authenticated identity↔address binding

This entry says how a node learns, with proof, which network address belongs to which identity. In a **CEG/RET stack there is no DNS**: a node resolves a community member to a *reachable address* with no trusted nameserver. The `transport_destination` field is the wire-format primitive that makes that resolution **authenticated** instead of trust-on-first-use. Integrity at the addressing layer: you can prove who you are routing to. Among other things, the entry also sets the transit KEX pair and the onion hop key that ride the same binding, and the marker by which a node opts out of relaying.

**The layer split it closes.** A node's Reticulum destination is a *dedicated dual-key transport identity* `hash(x25519 ‖ ed25519)`. It is deliberately **separate** from the federation signing key (the federation seed never enters the node's transport substrate). So "destination D belongs to federation key K" is a claim that must be *proven*, not assumed. A bare Reticulum announce only proves the announcer controls *that transport identity*, not that it legitimately belongs to K (any peer can announce `key_id=registry-steward-us` paired with an adversary destination → senders route to the adversary).

**The binding = a federation-key-signed `identity_occurrence` carrying `transport_destination`.** The occurrence is admitted only when `attesting_key_id == identity_key_id` (or a current occurrence of it), and it carries the composite signature ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). So the binding `destination_hash ← identity` is cryptographically authenticated. A spoofer cannot forge an `identity_occurrence` signed by the real key. This makes the signed-announce attestation a **first-class, federation-wide, auditable CEG shape**. The directory holds it as the durable source of truth, and the announce app-data MAY carry it for self-authenticating discovery. An owned node's route is the exception: its owner hands it, or a referral does, and no forwarder serves it ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)).

**Conformance**: a Consumer resolving a member's address MUST verify:

- (1) the `identity_occurrence` signature against the member's federation key;
- (2) that `destination_hash` recomputes from `reticulum_x25519_pubkey`, `reticulum_ed25519_pubkey`, `app_name`, and `aspects` per the **[CC 3.3.6.3](#3.3.6.3)** pinned algorithm (no free-floating hash); and
- (3) the occurrence is non-superseded + within `valid_until` at resolution time.

An unauthenticated announce (no matching signed `transport_destination`) is **advisory-only**: usable as a routing hint, never as an authorization. Rotating the Reticulum destination (new transport identity) is a new `identity_occurrence` `supersedes`-ing the prior: location changes without touching federation identity or community membership. A seated serve node is the exception: the accord holders re-bind its destination and transit pair by a cosigned `transport:canonical_rebind:v1` row ([CC 3.1.3](#3.1.3)). It is counted at a strict majority of the holders of the bundle in force, or a later bundle re-seats the node ([CC 4.2.1](part_4_composition_governance.md#4.2.1)). Its own rotation counts only after a re-bind has landed; before that, no node counts it (`serve_transit_pair_rotation_before_rebind`).

**The transit KEX binding (normative).** A node that relays carries one **transit public key** `transit_xwing_pubkey` on this `transport_destination` binding: exactly 1216 bytes, the X-Wing public key `pk_M ‖ pk_X`, the ML-KEM-768 encapsulation key of 1184 bytes then the X25519 key of 32 bytes. It carries the key with the four properties of [CC 3.3.6.1](#3.3.6.1): attester = the identity, hybrid-signed, rotatable via `supersedes` without touching the signing `key_id`, replicated inside the occurrence envelope.

**A seat's transit key (normative).** A seated serve node's transit key is first the one its binding in the genesis bundle carries ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)), and it moves only by `transport:canonical_rebind`, counted by the accord's holders. A binding of this form carries `transit_xwing_pubkey` only. A node of this form takes a seat's `transit_xwing_pubkey` from the bundle or from such a re-bind, and a seat's own binding that carries another key is not honoured.

**The binding's members (normative).** The binding is a row of the family `identity:occurrence`, authored and signed by the identity it binds. Its payload carries these members, each at its top level ([CC 2.6.1.4](part_2_the_grammar.md#2.6.1.4)):

| Member | Type | Required when |
|---|---|---|
| `transport_destination` | a map of exactly five members, no more: `reticulum_x25519_pubkey`, `reticulum_ed25519_pubkey`, `app_name`, `aspects` and `destination_hash` ([CC 3.3.6.3](#3.3.6.3)) | always |
| `transit_xwing_pubkey` | 1216 bytes, beside `transport_destination` | on a node that relays, and on every seat |
| `onion_hop_xwing_pubkey` | 1216 bytes, beside `transport_destination` | on a node that relays, and on every serve node |
| `onion_relay` | exactly the map `{"opt_out": true}`, or absent | on a node that opts out of relaying |
| `refs` | the node's own key record, by row id under the `also` role `cites` | on a seat's binding |

**Key separation is normative and admission-enforced**: the transit pair is distinct from the signing keys, from the content KEM keys of 3.3.6.1, and from the Reticulum link x25519 above. A binding that reuses any of them is refused.

**Scope of the admission check:** admission enforces the separation **in-row**, the transit pair against every key carried on the same signed row. Those keys are the RNS link x25519, the transport ed25519, the signer's pinned key, and the content KEM keys of 3.3.6.1 when they ride this row. That is exactly as 3.3.6.1 scopes its own check. Separation from keys carried on a *different* row (the content KEM keys of 3.3.6.1 when they ride a separate occurrence row) is the **producer's duty**. That is because an admission verdict that depended on which row arrived first would differ between nodes holding the same rows ([CC 3.2](#3.2) T8 vii).

**What a dialler may seal to.** An initiator opens a sealed link ([CC 5.3.3.10](part_5_transport_substrate.md#5.3.3.10) E1) only to a transit pair authenticated to the identity it means to reach:

- this binding, hybrid-signed by that identity and passing the in-row separation, from whatever source it was obtained;
- a Rooted binding; or
- the pairing pin of [CC 3.2](#3.2) adding a device (f).

**Rooted standing is not required to seal.** It governs what the peer may be served ([CC 3.2](#3.2) T8). A not-yet-Rooted sealed link carries the bootstrap kinds, the allegiance rows and the pairing plane. It also carries rows addressed to the peer and the rows a bounded cohort delivers to it as a member ([CC 5.3.4](part_5_transport_substrate.md#5.3.4)). So two peers who hold each other's signed bindings seal and root each other with no canonical in the path.

**A bare or unsigned announce never supplies a pair.** A dialler holding none fetches this row by the pre-seal route request of [CC 5.3.3.10](part_5_transport_substrate.md#5.3.3.10) E1, verifies it, and seals. It falls back to the pairing pin only where no responder can be reached.

**The cross-row case** is closed at use, not at admission. A consumer that resolves a relay's transit pair and finds it equal to any key on the identity's current occurrence treats the node as carrying **no valid transit pair** (it cannot relay). That verdict is deterministic over the fold and never over arrival order, with no retraction row.

**The key that binds a non-member relay** in the [CC 5.3.3.10](part_5_transport_substrate.md#5.3.3.10) E1 hop-by-hop hybrid KEX is this pair: the relay's published static pair against the initiator's ephemeral hybrid key inside the link's first exchange. The static half binds the relay to its identity, and the ephemeral half gives per-link freshness. Pattern, label, info layout and rotation cadence are the verifier's.

**What does not bind a relay.** A KeyPackage init key is refused as a hop key (it is a cohort credential, and a relay holds no cohort secret, E1 and [CC 5.4.6](part_5_transport_substrate.md#5.4.6)). An ephemeral-only exchange is insufficient on its own (the relay would be authenticated only by the classical RNS link proof, which E1 forbids).

**A node whose current occurrence carries no valid transit pair cannot relay** (fail-secure, as 3.3.6.1 excludes a recipient with no ML-KEM key). A consumer resolves a peer's KEX pubkeys from this signed binding and never from a bare announce.

**1+4 preserved**: one optional field-set on the existing binding, no new subject_kind, no new replication kind.

**The onion hop key (normative).** A relaying node, and every serve node, carries a static **X-Wing onion hop public key** `onion_hop_xwing_pubkey` on this `transport_destination` binding. Each carries it with the same four properties as the transit pair: attester = the identity, hybrid-signed, rotatable via `supersedes` without touching the signing `key_id`, replicated inside the occurrence envelope. The hop key is the key an onion packet's layer for this hop is encapsulated to ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)).

**Key separation is normative and admission-enforced in-row exactly as for the transit pair**: the hop key is distinct from the transit pair and from every other key on the same signed row. A binding that reuses one is refused. Separation from keys on a different row is the producer's duty. A consumer that finds the hop key equal to any key on the identity's current occurrence treats the node as carrying no valid hop key.

**A node with no valid hop key cannot relay onion traffic.** A node that has opted out of relaying carries none. A serve node with none does not conform to [CC 5.4.6](part_5_transport_substrate.md#5.4.6).

**The opt-out marker (normative).** A node that opts out of relaying for others ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)) carries `"onion_relay": { "opt_out": true }` in the signed envelope of this binding. The marker is hybrid-signed like the rest of the row and absent by default. The node withdraws its hop key on the same superseding row. The marker takes the node out of the layer deal, and the absent key makes a stale route through it impossible.

A serve seat carrying the marker is out of conformance (`seat_opted_out`). Which node may opt out and which may not is the rule of [CC 5.4.6](part_5_transport_substrate.md#5.4.6).

**The marker is explicit** because an absent hop key alone is ambiguous. It could mean opted out, not yet capable, a key not yet minted, or a seat in violation, and the register, the client and the conformance witnesses tell those apart.

**The hop key's shape (normative).** The member `onion_hop_xwing_pubkey` is one byte string ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)) of exactly 1216 bytes, the X-Wing public key `pk_M ‖ pk_X`: the ML-KEM-768 encapsulation key of 1184 bytes, then the X25519 key of 32 bytes. Its earlier form is [CC 8.11.20](part_8_appendices.md#8.11.20).

**It lives in the signed envelope only, never in a typed column**, so the row's content hash does not depend on a store's projection.

**What is refused.** A key of the wrong length is refused as malformed, under the same rule as the transit key. The reuse refusals read the key's halves, bytes 0..1184 and bytes 1184..1216. A half equal to either half of `transit_xwing_pubkey`, to either half of `encryption_pubkeys` on the same row, to the transport x25519 or ed25519, or to the signer's pinned keys is refused. The token is `onion_hop_ml_kem_768_reuse` for the first half and `onion_hop_x25519_reuse` for the second.

#### 3.3.6.3 `rns` — RNS destination-hash algorithm (pinned)

This is a **two-stage** hash — it is **NOT** a single SHA-256 over a flat `x25519 ‖ ed25519 ‖ app_name ‖ aspects` preimage. The naive flat form yields a *different, wrong* value, so the algorithm is pinned exactly below for independent recompute.

Pinned constants (SHA-256 throughout — RNS `full_hash`):

| name | value | RNS origin |
|---|---|---|
| `NAME_HASH_LEN` | **10** bytes | `Identity.NAME_HASH_LENGTH` = 80 bits |
| `DEST_HASH_LEN` | **16** bytes | `Reticulum.TRUNCATED_HASHLENGTH` = 128 bits |

Algorithm:

```
# 1. Expanded name — UTF-8. app_name, then each aspect dot-joined, IN THE FIELD ORDER.
# The identity hexhash is NOT included (RNS computes name_hash with identity=None).
expanded_name = app_name
for aspect in aspects: # `aspects` in the field's given order
  reject if "." in aspect # dots are illegal inside an aspect
  expanded_name += "." + aspect

# 2. name_hash = first 10 bytes of SHA-256(expanded_name)
name_hash = SHA256(utf8(expanded_name))[:NAME_HASH_LEN] # 10 bytes

# 3. identity_hash = first 16 bytes of SHA-256(x25519_pub ‖ ed25519_pub)
# Key order is reticulum_x25519_pubkey (32) THEN reticulum_ed25519_pubkey (32) —
# RNS get_public_key = pub_bytes (X25519) ‖ sig_pub_bytes (Ed25519).
identity_hash = SHA256(reticulum_x25519_pubkey ‖ reticulum_ed25519_pubkey)[:DEST_HASH_LEN] # 16 bytes

# 4. destination_hash = first 16 bytes of SHA-256(name_hash ‖ identity_hash)
# addr_hash_material is the 26-byte concat (10 + 16); final hash truncates to 16.
destination_hash = SHA256(name_hash ‖ identity_hash)[:DEST_HASH_LEN] # 16 bytes
```

**Pinned source**: the Reticulum reference implementation's destination-hash and identity routines (`full_hash` = SHA-256; `truncated_hash`; the public key = `pub_bytes ‖ sig_pub_bytes`; `TRUNCATED_HASHLENGTH = 128`). **CEG owns this reproduction**: it is the closed conformance source and does **not** float with upstream Reticulum — a future upstream hash change is a deliberate CEG version bump, never silent drift. A verifier that recomputes `destination_hash` per the four steps above and compares for byte-equality has performed the destination-authenticity check; a mismatch MUST be treated as an unauthenticated (advisory-only) announce.

**1+4 preserved** — `transport_destination` is one optional field on the existing `identity_occurrence` subject_kind ([CC 3.3](#3.3) mechanism; no new subject_kind). Twelfth path ([CC 1.7](part_1_foundation.md#1.7)) — the wire format expresses **its own addressing layer** (DNS-free, self-certifying member resolution) by composition.

#### 3.3.6.4 `self-roster` — The key roster of a self: one fedID, its keys, who may act and how the roster changes (normative)

This entry sets out the key roster of a self: one fedID, its keys, who may act and how the roster changes. It also says what the self-roster model checks.

**One self, one string.** A self is one fedID ([CC 2.6.8](part_2_the_grammar.md#2.6.8)): one person, one `key_id` string, the same on every device. It is what owner-bindings, occurrences, contacts and a shared identity code name. The keys that may sign as that self are its **roster**: the `identity_occurrence` rows under `identity_key_id`. Each roster key lives on one node and a node holds at most one roster key of a given self; the node's own key is a different key ([CC 3.4.7.3](#3.4.7.3)). The genesis key is roster key one and nothing more: the fedID's fingerprint is derived from it. The string survives as the self's name if that key is later evicted, and resolution then verifies the roster chain back to it.

**On the wire:** the genesis key's eviction is an `identity_occurrence` revocation of the pair (fedID, fedID) signed by another live roster key, landing under the two paths below. The genesis key revoking that pair itself retires its transport self-occurrence and evicts nothing. An evicted genesis key is not re-established by a later assertion of the pair, and the fedID string keeps naming the self. A revocation of the pair that carries no roster-door vote does not evict.

**Naming a roster key.** A roster key is named by its identity reference, the thumbprint of its whole composite key ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)), and is the fedID's by its occurrence under `identity_key_id`. The rest of this paragraph is the earlier form's ([CC 2.6.8](part_2_the_grammar.md#2.6.8)). A roster key other than the genesis key is named `<fedID>-<fingerprint>`. The whole fedID string is the [CC 2.6.8](part_2_the_grammar.md#2.6.8) label. The fingerprint is the first ten lowercase base32 characters of SHA-256 over the key's *own* raw Ed25519 public key. The name is the 2.6.8 form exactly, verifiable against its own key. It carries no device name (the node key carries that). It cannot be read as another person, because the genesis fingerprint is inside it. Two spellings are refused: a device-derived id (`device-<hex>-<fp>`), and `<label>-<own fingerprint>` with the bare label, which reads as a second fedID. The 2.6.8 rule that a consumer verifies a `key_id`'s fingerprint against the public key it obtains holds for the genesis key for the fedID itself and for each roster key for its own id. A consumer MUST NOT treat a roster key id as a different identity.

**Authority of a roster key.** Any live roster key signs *as the fedID* for every owner act ([CC 2.7.5](part_2_the_grammar.md#2.7.5)): consent, an owner-binding and its widening, root acceptance ([CC 3.2](#3.2)), the self room, contacts, and approving the next device. Nothing is reserved to the genesis key. A special genesis key would be a single point of loss, which contradicts the invariant below. A gate that asks whether the author is the owner or steward MUST accept a live roster key of the same fedID at the row's signed `asserted_at`, not only the key named on the binding. That `asserted_at` is bounded by the past-freshness window W of the admitting substrate (`asserted_at_stale`), so an evicted key can backdate an owner act into its old live window by at most W, and no further. That bound is the same one the consent fold puts on a backdated grant ([CC 2.6.7](part_2_the_grammar.md#2.6.7)). In a private room ([CC 3.1.3.2](#3.1.3.2)) no roster key signs. Each device holds its own room key in the person's voice and makes its own bindings. A further room key is seated by the room keys of that voice already live there, and its seat row commits to the same person.

**The bound applies only to a key that has lost standing:** W is checked when the author key is not a live roster key of the self *at receipt* — evicted, revoked, or never seated. A row signed by a key that is still live admits at any age, so a new device syncing a self's history admits its legitimate old rows. That is because the backdating threat exists only for a key that has lost standing.

**Maintenance: the two paths.** An addition or an eviction is a proposal signed by a live roster key; one open proposal per proposer. With **two or more** live keys it lands by either path:

| Path | What lands the proposal |
|---|---|
| The **quorum path** | a strict majority of the live roster, proposer counted, approves and it lands at once |
| The **lone path** | the window `W_self` = 86 400 s elapses and no strict majority of the *other* members objects, and for an eviction the target was silent all window (any signed act by a roster key answers every open proposal and proves the key is not lost) |

A vote from an evicted key is void.

**The proposer's own withdrawal (normative).** The proposer MAY withdraw its own open proposal, an addition or an eviction, since the proposal is its own row ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 1). The withdrawal is the proposer's own voice, on a clause of its own, and it is read after the majority's approval. An approval that is met stands against a withdrawal. A withdrawal with no majority approved gives `refused` at once. An approval that has the withdrawal in its past approves nothing. The proposer's approval by opening still counts toward a majority that formed. A withdrawal signed by any other key is no voice. A lone landing that states `landed` with the withdrawal in its past concludes nothing. A withdrawal concurrent with a lone landing is recounted with it, and the proposal is then contested ([CC 2.7](part_2_the_grammar.md#2.7), the window). A withdrawal that names the landing came after it and changes nothing. A landed eviction is a revocation, and nobody withdraws it.

**The lone path is a window of rows (normative).** A roster change binds others. So the lone path closes by a signed row and never by a node's own clock ([CC 2.7](part_2_the_grammar.md#2.7), the window). The window's opener is the proposal. Its other two rows are of the family `window:{state}` ([CC 3.1.3](#3.1.3)).

*The held row.* A roster key signs a `window:held` row to say that it holds the proposal. The row names the proposal in `refs.target`, and it MAY name other rows. It names no head, and it names no row in `refs.prev`. A held row MUST NOT have in its past a row the proposal's target signed, other than what the proposal has in its own past. One that does is no held row, and a landing that names it concludes nothing. Its `asserted_at` is the instant from which that key counts the window. A held row is not a receipt ([CC 2.7](part_2_the_grammar.md#2.7)), and it keeps no act in force.

*The landing.* The same key signs a `window:landed` or a `window:refused` row, and that row is the landing. It names the proposal in `refs.target` and its signer's own held row in `refs.prev`. It names every row it counted in `refs.also.cites`, and it names no head. The row under `refs.prev` MUST be a `window:held` row of the same proposal by the landing's own signer, and otherwise the landing concludes nothing. The window has elapsed when the landing's `asserted_at` less the held row's `asserted_at` is at least `W_self`. With either instant missing it has not elapsed. No instant of one signer is compared with another's.

*Who concludes.* Any key seated in the roster at the head the proposal names MAY sign a held row and a landing. The proposer may, and so may the target of an eviction. One key signs each row, and no second signer signs it. A landing by any other key concludes nothing.

*A count that is met.* A count that is met needs no clock and no concluder. A strict majority of the roster approving gives `landed` at once, the proposer counted. A strict majority of the others objecting gives `refused` at once. Neither needs a landing row. One signer that answers both ways says nothing.

*What a landing concludes.* A landing concludes only where the outcome it states is the one the policy gives over the landing's own past. The answers counted are the answers in that past. Short of both counts, there is no outcome until the window has elapsed. An eviction is then `refused` where the target signed any row that is in the landing's past and not in the held row's past. Otherwise the proposal is `landed`. A landing that states another outcome concludes nothing, for every reader and in every arrival order.

*Recount.* An answer concurrent with a landing is counted with the landing's past, and so is a row the target of an eviction signed ([CC 2.7](part_2_the_grammar.md#2.7), the window). The landing stands only if the policy still gives the outcome it stated. A row signed by a key whose seat was ended is counted only where the row that ended the seat has it in its past. An answer that names the landing came after it and changes nothing. A second landing names the earlier landing and the late row among the rows it counted. A held row and a landing are never withdrawn, and only a later landing that names a landing answers it.

*The outcome.* A proposal is **open** while no count is met and no landing of it has concluded. Where a count is met and no landing has concluded, the proposal is landed or refused as the count gives. Where a landing has concluded, the proposal is **contested** while no landing stands, or while two landings that stand state different outcomes. Otherwise it is landed or refused, as the landing that stands states. While a proposal is open or contested, nothing it would change has changed. The target of an eviction stays seated, and the key of an addition is not seated. A client shows a lone-path proposal as open, contested, landed or refused.

*What the lone path costs.* Four costs are stated so a person knows them.

- A lone landing is never final against a roster key that can still sign. An answer that leaves the landing unnamed is recounted against it.
- The window's length is the concluder's own word. A thief holding one key can sign the proposal, the held row and the landing at once, with instants a day apart. What stops the thief is any row the owner signs, and never the clock.
- An absent owner looks lost. A reader offered only the thief's rows reads the eviction as landed.
- An owner with one live key cannot evict a stolen key whose holder signs any row.

*An addition.* An addition has the eviction's table without the target's silence. While it is open or contested, the key is not seated. One objection of two others does not stop a lone addition. So a holder of one key of three adds a key after the window, unless both other keys object. At any size, only a strict majority of the others refuses it. That is weaker than the eviction, where any row of the target refuses.

**Three readings the model fixes.**

- The window is measured between two instants of one key, its held row's and its landing's, and never from the proposer's signed `asserted_at`. So a lone-path landing is a signed row that every node reads alike.
- Both thresholds are counted over the roster the proposal names. A proposal made on a roster that has since changed is signed again on the roster as it stands at that signing, so a second eviction is never held to the roster the first one changed.

**The head a self-roster row names.** Every `identity:occurrence` and `identity:occurrence_revocation` names in `refs.head` the last landed self-roster row its signer stood on, a bind or an eviction. The first bind of a new identity names the genesis key's own record. An eviction carries the proof of its signers: it cites each voice's key record and, where that key is bound by an occurrence, the occurrence ([CC 2.6.1.7](part_2_the_grammar.md#2.6.1.7)). Those rows are among its ancestors, so a node that serves or carries the eviction serves them with it ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A row that merges tips names the others in `refs.further_heads`, as a roster version does ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). The roster at a set of heads is the genesis key, plus every landed bind, less every landed eviction reachable from any head named. Both thresholds are counted over it. A row waits while a head it names is not held.

A row naming a head of which the reader has acknowledged a successor is a sibling. It is void for that reader, and never lands a change by a count over that head ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). A merge names every tip the reader has acknowledged. A reader that has acknowledged nothing reads such a row as one tip among several, and its roster is the fold of the tips ([CC 2.7.8](part_2_the_grammar.md#2.7.8)). So a stolen genesis key that names the genesis head moves no reader that has acknowledged a later bind; a reader with no acknowledgement of its own is the residual of [CC 2.7.9](part_2_the_grammar.md#2.7.9). A model checks each of these rules against a plant.
- The door is a person's: it governs the roster of a user fedID. A node holds one key ([CC 3.4.7.3](#3.4.7.3)) and an agent's occurrence is single-signer, and neither runs these paths. Single-signer means one authorising signer: the bound key's own statement is its proof of possession, never a second authority ([CC 3.3.6](#3.3.6)).

**A self states no end of its own.** A `user` key record MUST NOT state `valid_until` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), since no person loses their self to a clock. A roster key's occurrence MAY state an end ([CC 3.3.6.2](#3.3.6.2)), and any live roster key renews it. A device's own node key is a `node` key and ends by its own record. The roster key on that device does not end with it.

*The votes and the policy.* Votes travel on `objection:{state}` ([CC 3.1.9.2](#3.1.9.2): `objection:assent:v1` and `objection:raised:v1`; an answer carries `cohort` = `self`, `cohort_key_id` and `grounds`, and names the proposal in `refs.answers`). The proposal is the proposer's own occurrence or revocation row, named by its row id. An addition's proposal is an `identity:occurrence` placed at `self`, signed by a live roster key and cosigned by the new key. A further statement on an eviction's revocation row, by another key seated at its head, is that key's approval. An answer whose own past already holds a met count changes nothing. A key counts once, however many answers it signs. The policy is two rows of the governance table ([CC 4.5.13](part_4_composition_governance.md#4.5.13), `self_roster_add`, `self_roster_evict`): enact a strict majority, cancel a strict majority of the others, floor one key, window 86 400 s. This is the one roster where a floor of one voice is right, because every key is the same person's. The same policy as the constitutional halt ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)): one actor's act, a window, the standing set deciding whether it stands.

*One key and two keys.* At **one** key the addition is unilateral: the owner's approval of the device that is joining, which is the add-device flow. At **two** keys the quorum path is both keys and the lone path is the other key's silence. So an honest pair lands at once, and a theft of one of two is a stalemate (each side objects to the other's eviction and the thief can block an addition). Safety holds through that stalemate, and nothing resolves it on the wire. That bound is stated so a person knows it: a self SHOULD hold three keys.

*What changes the roster.* An occurrence of a key that is not seated at the head it names is an addition, wherever it is placed. An occurrence of a key seated at that head changes nothing in the roster. The same key's occurrences at other cohorts are placements of a seated key ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). Each is signed by one live roster key, is answered by no vote, and is signed only after the addition lands. Two additions signed by keys of one self, neither in the other's past, seat neither key until both are signed again.

**What the self-roster model (pinned by the register) checks.** The model shows this, case by case:

| Case | What the model shows |
|---|---|
| Three keys, one stolen | the policy closes |
| Three keys, two lost | the policy closes |
| Four keys, one stolen and one lost | the policy closes |
| One key, an addition | the one-key addition lands at once |
| One key, stolen | the loss of the self (`Inv_SelfSurvives` fails, the stated bound) |
| Two keys, one lost | closes |
| Two keys, one stolen | stalls (safety holds, recovery does not) |
| A stolen genesis key naming the genesis head | void for a reader that acknowledged a later bind (the model of the head a row names) |
| A merge of a tip that evicted a key and one that did not | the key stays evicted (the model of the head a row names) |

The stolen device ranges over every member, the genesis key included. The unilateral door fails in two steps. Quorum alone cannot recover two lost keys. The lone path alone never evicts a thief who keeps using the device.

Residuals named rather than closed:

- an owner absent for a whole window looks lost;
- one stolen and one lost of three is a tie;
- two stolen of four is a stalemate;

- a stolen key not yet evicted dates its rows at any instant, because W binds only a key that has lost standing.

### 3.3.7 `consent-directed` — `consent:replication` — directed federation-peer replication consent

This entry says how a node records its consent to replicate a class of its own attestations to one named peer node. Among other things it gives the row's shape, what the row does not enforce, how the grant is revoked and paired, and the cohort allow list an owner's grant may carry.

`consent:replication` is a **member of the [CC 3.3.1](#3.3.1) `consent:*` family, open in its parameters** ([CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) discipline). It is **not a new structural primitive** (the 1+4 surface is frozen; this rides the existing `scores` attestation_type and adds no envelope field). It names a consent shape the rest of the family does not. The shape is a fabric **node's** standing grant to replicate a class of its own attestations to a **named peer node**, as distinct from a **subject's** consent over a target Contribution.

**The problem it solves.** Cross-node propagation is governed by [CC 4.4.3.4 / CC 5.2](part_5_transport_substrate.md) `cohort_scope`. A node **inside** a community (e.g. the [CC 3.2](#3.2) / [CC 8.1](part_8_appendices.md#8.1) `ciris-canonical` infrastructure community) shares with co-members by community-cohort membership. No per-peer object is needed. A node **outside** that group has no membership edge to ride. So an out-of-group peering needs an **explicit, auditable, revocable** consent object. Concrete case: an in-group lens node replicating `capacity:*` to an out-of-group monitoring node, which replicates its [`observation:reachability:v1`](part_8_appendices.md#8.1.3) rows back. `consent:replication` is that object.

**Shape.** The grant is a bare `scores` Contribution on the dimension **`consent:replication:{version}`** (canonical `consent:replication:v1`). Its `author` is G, the granting node. The recipient peer P is the row's `sub` and the one entry of `subject_key_ids`. It is standing (not bound to a target Contribution). It is hybrid-signed and admitted **federation-tier** (it authorizes cross-node flow — not local-tier-eligible, [CC 5.3.2.2](part_5_transport_substrate.md#5.3.2.2) discipline). It carries `cohort_scope: federation` (the grant itself is a public governance record). A grant that an unannounced node signs or is named in is never placed at `federation` ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)). Such a grant is placed at `self` with the peer named, and is held by the signer's person's own nodes and the peer alone.

**A grant at `federation` cites both bindings (normative).** A grant placed at `federation` names, under the also role `cites`, the federation owner-binding of each of its two nodes. Where a cited binding is not held, the grant waits. A grant that cites none for a node, or cites one that is ended or not at `federation`, is not placed at `federation`.

```
scores {
  // ── the CWT claims (CC 2.6.1.1) ──
  sub: P, // the single recipient peer authorized to receive
  // ── envelope-level (CC 2.1 table — frozen surface, untouched) ──
  author: G, // the granting (sending) node, or the owner on an owner's grant
  dimension: "consent:replication:v1",
  score: <score>, // within the row's declared polarity (signed, CC 3.1.5); a withdraws/recants retracts, never a score value
  subject_key_ids: [P], // exactly one entry, equal to sub
  cohort_scope: "federation", // "self" on an owner's cohorts grant; never federation where a node is unannounced (above)
  witness_relation: "self", // REQUIRED — G attests its OWN replication intent
  valid_until: <optional ms-time>, // optional — time-boxed peering, later than asserted_at (CC 3.3.5 staleness)
  refs: { also: { cites: [...] } }, // at federation: the federation owner-binding of each node (above)
  // ── payload-level (CC 2.3.2.3 — subject_kind selects the schema; NOT envelope fields) ──
  subject_kind: "consent_replication",
  grants: "replication", // constant
  attestation_prefixes: ["capacity:"], // a CC 2.6.1.2 set, sorted ascending + deduplicated
  for_key_id: N, // on an owner's grant only: the one node it is for (below)
  cohorts: [...], // OPTIONAL — on an owner's grant for one of their own nodes only: the node's cohort allow list (below)
  asserted_at: <ms-time>,
}
```

**Admission is by key registration; consent is the governance record (normative honesty).** The substrate gate that lets P's corpus *admit* G's replicated rows is **G's key existing in P's `federation_keys`** (registration), plus the [CC 3.4](part_3_the_namespace.md#3.4) reserved-prefix identity rules. `consent:replication` does **not** add a substrate admission check — by design, exactly as [CC 3.3.14](#3.3.14) authorization is consumer-policy, not wire. **This posture is family-scoped, not the general rule.** It governs `consent:replication` and says nothing about other `consent:*` leaves. `capacity:*` carries a substrate-side consent **admission** gate on a grant whose `scope` covers `analyze:capacity`, per [CC 3.4.5](part_3_the_namespace.md#3.4.5). That is the one place where a consent record is load-bearing at admission rather than only in governance. What `consent:replication` provides is the **auditable, revocable, bilateral record of intent**: the wire-format answer to "did G consent to send this to P, and for which prefixes?" Each direction is an independent unilateral grant. G→P and P→G are two separate `consent:replication` Contributions. A bilateral peering is ratified iff both are present.

**Revocation (normative).** A `withdraws`/`recants` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)) from G against its own `consent:replication` grant retracts the consent. Because admission is key-rooted (above), revocation has teeth only if honored. On revoke, **the granting node MUST cease replicating the named prefixes to P and SHOULD deregister/expire P's directory authorization for them**, and **a consumer MUST treat rows replicated from G under a withdrawn grant as non-conformant**. This follows the [CC 4.5](part_4_composition_governance.md#4.5) location-proof precedent: the wire cannot un-send bytes a peer already holds; it can mark forward-only and oblige cessation. A grant carries optional `valid_until` ([CC 3.3.5](#3.3.5) semantics) for time-boxed peering.

**Conformance shape.** The grant is conformance-gradable as follows. Its **envelope-level** fields are exactly:

- `attesting_key_id = G`.
- `dimension = "consent:replication:v1"`.
- `score` within the row's declared polarity (`signed`, the [CC 3.1.5](part_3_the_namespace.md#3.1.5) catalogue row). Magnitude is not load-bearing and a retraction is a `withdraws`/`recants`, never a score value.
- `subject_key_ids = [P]` (the **single** recipient peer).
- `cohort_scope = "federation"`, except where the shape above places the grant at `self` or holds it between the two nodes.
- `witness_relation = "self"` (**REQUIRED**). A G→P grant is G attesting about its *own* replication intent. Pinning `self` is what forecloses a third party forging a grant in G's name, since only G signs with G's key as the attested-intent-holder.
- Optional `valid_until` (the [CC 2.1](part_2_the_grammar.md#2.1) envelope field, [CC 3.3.5](#3.3.5) staleness semantics) for time-boxed peering.

The grant's parameters — `grants` (the constant `"replication"`) and `attestation_prefixes` — are **payload-level** members ([CC 2.3.2.3](part_2_the_grammar.md#2.3.2.3)) carried under `subject_kind: "consent_replication"`, **NOT** envelope fields. This is *exactly* why 1+4 is preserved: the CC 2.1 envelope table is untouched.

`attestation_prefixes` is the [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2) set of [CC 3.1](part_3_the_namespace.md#3.1) namespace-prefix strings G consents to replicate (trailing `:` significant — e.g. `"capacity:"`), **sorted ascending + deduplicated**. So two implementations holding the same grant agree byte-for-byte on `(G, P, prefix-set, validity)`, and revocation-scope matching is deterministic. For the [CC 6.1.5.2](part_6_the_coherence_mathematics.md#6.1.5.2) corpus-replication track, `attestation_prefixes` additionally admits corpus `subject_kind` class names. Naming a corpus class here **is** its pin authorization (the owner then *elects* to spend storage budget pinning it, per [CC 6.1.5.2](part_6_the_coherence_mathematics.md#6.1.5.2) B2).

**Bilateral pairing + partial revocation (normative).** `G → P` and `P → G` are independent unilateral grants. Each SHOULD carry `topical_relation: bilateral_pair` (the [CC 3.3.1](#3.3.1) `consent:partnership_grant`/`consent:partnership_accept` precedent) so a consumer can pair them. A bilateral peering is ratified **iff both are present and live**. A `withdraws`/`recants` against a grant retracts it **whole**. A producer **narrowing** the prefix set (dropping `capacity:` while keeping another) MUST `supersedes` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)) the grant with a new one carrying the narrower `attestation_prefixes`. It MUST NOT silently drop a prefix from a still-live grant. A grant changed or renewed in any other way is likewise a `supersedes` of the earlier grant, and names no predecessor another way. A silent narrowing is indistinguishable, to a consumer, from no change. The cessation obligation above can only attach to an explicit retract/supersede.

**An owner's grant names its node (normative).** An owner's grant names in `for_key_id` the one node it is for, and moves that node's rows only. An owner's grant that names none is malformed. A node's own grant carries no `for_key_id`.

**The per-node cohort allow list rides this grant (normative).** When the grant is an **owner's grant for one of their own nodes** ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)), it MAY carry the payload member **`cohorts`**. The member is the owner's group cohorts whose content that node is to receive. A grant that carries it is placed at `cohort_scope: self`, because the owner's per-node policy is held there ([CC 6.1.5.3](part_6_the_coherence_mathematics.md#6.1.5.3)).

*The entries.* Each entry is an object `{scope, target}`: `scope` ∈ `self` \| `family` \| `community` \| `affiliations` (closed), `target` the group's key id, byte-exact, and absent on `self`. The array is a set ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)), sorted and deduplicated before signing. An unsorted, duplicated, unknown-scope or empty-target entry is refused as malformed.

*`self` and the empty array.* With the member present, a node receives `self` content only where `self` is listed, beside the two arms below. An **empty array** means *explicitly none* and is distinct from an absent member, which means *the class default*.

*Editing the list.* There is no separate policy row: the allow list *is* this member. So editing it is a `supersedes` of the grant, narrowing included, under the no-silent-narrowing rule above.

*The class default.* **When the member is absent, the node's class decides.** A **personal** device receives every cohort its owner is in, and an owned agent its owner's `self`. A **server** or infrastructure node receives **no** `self` content beyond the two arms below, and **no** `family` content unless the list names it.

*Where the class is read.* The class is the **`device_class`** of the node's own `identity:occurrence`, whose `identity_key_id` and `occurrence_key_id` are the node's identity ([CC 3.3.6](part_3_the_namespace.md#3.3.6)), and `server` where none is held, since a server receives less. It is never the grant and never the key record (whose `identity_type` says only that the key is a `node`). The classes are: **personal** = `phone` \| `laptop`; **server class** = `server` \| `embedded` \| `service`. The node's person is read from its owner-binding ([CC 3.2](part_3_the_namespace.md#3.2)); a node with no owner-binding to the owner is not one of the owner's devices and receives no personal content.

*What reaches the node regardless.* Either way the two arms of CC 6.1.5.3 hold regardless of the list: rows that originate on the node and rows that refer to it always reach it.

*On any other grant.* A `cohorts` member on any other `consent:replication` grant (a node-to-peer grant) is refused as malformed.

*No new wire surface.* The member adds no envelope field and no attestation type.

**1+4 preserved** — `consent:replication:{version}` is a `consent:*` leaf, open in its parameters, on the existing `scores` type ([CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1)). It adds no new attestation_type, no new envelope field (the `grants` / `attestation_prefixes` parameters are payload-level per CC 2.3.2.3, above) and no new replication kind (it replicates as an ordinary attestation). The frozen wire surface is untouched.

### 3.3.8 `namespace-event` — Event-lifecycle dimension families
**Owning component**: NodeCore — registry rows at [CC 3.1.9](part_3_the_namespace.md#3.1.9) (content-ingestion families), per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1.

Dimensions emitted against `external_content:event_listing` Contributions. Open vocabulary per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis-vocabulary discipline; canonical states named here.

| Prefix | Description | Polarity |
|---|---|---|
| `event:lifecycle:{state}` | State-transition signal for an `event_listing`. Canonical states: `open` (initial admission; RSVPs accepted), `cancelled` (organizer-issued cancellation; composes with `withdraws` against the event Contribution), `completed` (post-event finalization), `superseded` (composes with `supersedes` for reschedule). Lifecycle state is consumer-side composition over the structural primitives + this dimension's latest non-superseded emission. | enumerated |
| `event:rsvp_count` | Published RSVP tally (scalar). Distinct from the underlying `topical_relation:rsvps` edge set ([CC 3.3.11](#3.3.11)) — `rsvp_count` is the publisher-asserted aggregate; the edge set is the auditable individual attestations. Consumer policy MAY reconcile divergence as a soft anomaly signal. | signed |
| `event:attendance` | Post-event attendance attestation, typically by event organizer `key_id`. Polarity carries organizer's confidence (e.g., turnstile-counted vs. honor-system). | signed |

### 3.3.9 `partner` — Operational-data subject_kinds — `organization` / `org_membership` / `partner_record`

**An organisation is an affiliation. The three kinds below are retired by amendment ([CC 4.5.1](part_4_composition_governance.md#4.5.1)): their names stay in this section so citations resolve, no substrate admits them as record kinds, and everything they carried lives on the affiliation record.**

The Portal's `Organization` is a community at `cohort_scope: affiliations` ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)) and nothing about an organisation is a record kind of its own:

- `org_id` is the affiliation's `community_key_id`;
- `parent_org_id` is `hierarchy` nesting;
- `org_type` is `affiliation_archetype` + `membership_basis`;
- a member is a `membership:{stage}` seat ([CC 3.1.3.2](part_3_the_namespace.md#3.1.3.2));
- a role is a `delegates_to` edge in the `hierarchy` whose `scope` set names what the member may do. `OrgAdmin` / `KeyManager` / `Operator` / `Viewer` are non-normative presets over scope sets. Admin scopes are open vocabulary, their canonical presets published as data with the family model manifest rather than listed here;
- a partner is `licensure:{community_key_id}:v1` with `partner_role:{role}` for the tier and `duty:{kind}` for obligations;
- founding is a founding record signed by its listed members under their own keys ([CC 3.1.3.2](#3.1.3.2)) — no administrator's door, no roster of permitted authorities.

The organisation that operates the canonical services is one such affiliation and uses the same rows. A delegated holder never stands in for the `consensus_protocol` on a roster or config change (roster events stay cosigned under the protocol), and a keyless affiliation's key manager holds the registration binding under the quorum's cosignature.

**An employee-steward is not punished for refusing (normative).** An organisation that names an employee as the steward of its agent takes on, in its affiliation charter, a duty toward that steward. It is the duty not to punish that steward for refusing an unlawful or unsafe instruction about the agent, and not to discipline a refusal that the steward records with its reason. The steward's name on the record is the organisation's accountability, not its shield.

**The retired kinds (informative).** `organization` carried an `org_id`, a name, an `org_type`, a parent, a partner link and a status. `org_membership` carried a `(user_id, org_id)` pair, a role and a status. `partner_record` carried a `license_id`, a licence type, capability sets, an autonomy tier, geographic restrictions, deployment and grace limits, a monotonic `revision` and the issue and expiry instants. Each rode `scores` with a subject_kind discriminator at the Commons tier, the issuer's own per-region store holding every piece of PII and business detail off the wire. The replication wire tokens `organization` · `org_membership` · `partner_record` name nothing a substrate admits.

**What survives of the retired kinds (normative).** These rules bind the affiliation record ([CC 4.4.3.12](part_4_composition_governance.md#4.4.3.12)) and the licence, which is the `licensure:{authority_id}` row ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)):

- *Projection minimisation.* An affiliation record and a licence carry only what the federation needs to enforce trust and authorization cross-region; PII and business detail stay in the issuer's own store and never federate. Minimisation is the emitter's discipline; the substrate admits and merges what is signed and is not a PII filter.
- *No payment-processor data (fail-secure).* Neither row carries payment-processor-derived data (customer ids, subscription ids, charge refs, card metadata), including through any open-vocabulary member; a substrate MUST refuse a row carrying a recognizable payment-processor identifier. Billing stays off-wire ([CC 3.3.10](#3.3.10)).
- *The M-of-N write rule.* A licence issued by an organisation counts only when its signature set meets the affiliation's `consensus_protocol` at the head it names, and is held while signatures are collected (the paragraph below; the [CC 3.2](#3.2) founder-quorum machinery). A signature set short of that protocol MUST NOT issue one, and one key suffices only where the protocol says so. Its set-valued members (capabilities granted and denied, geographic restrictions, allowed templates) are sets, sorted by their deterministic encoding ([CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2)), so M signers produce byte-identical bytes. The vector set includes the M-of-N identical-bytes round trip. This admission quorum is distinct from the region merge quorum of [CC 5.3.2.3](part_5_transport_substrate.md#5.3.2.3): the substrate's merge never counts signers.
- *Revision anti-rollback.* A licence carries a monotonic `revision`. A write with a lower `revision` than one held for the same `license_id` is kept and never wins the merge, so a stale `active` never overwrites a revocation. Current state is resolved by stable-id grouping, `supersedes` to amend and `withdraws` to revoke, and never requires chain completeness ([CC 3.5.1](#3.5.1)). The order among writes is the `monotonic_quorum` merge of [CC 5.3.2.3](part_5_transport_substrate.md#5.3.2.3): the greater `quorum_weight`, then the more restrictive state.

After this, the federation's own operational layer still moves only as signed envelopes: no cross-region byte moves outside one ([CC 1.7](part_1_foundation.md#1.7)).

**An organisation names itself as an authority by its `community_key_id` (normative).** When a licensing authority is an organisation, the `authority_id` segment of `licensure:{authority_id}` is the thumbprint of the affiliation's `community_key_id`, **not** a legal registration number (jurisdiction-scoped, mutable, PII-adjacent). That `community_key_id` is the `org_id` the retired record carried, through which the organisation's keys resolve under its `consensus_protocol` ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). The segment names the key set an emitter has to resolve to for its row to be the organisation's licensure rather than testimony about it ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)). This naming is not a gate on who may be an authority — anyone may, under their own key.

### 3.3.10 `settlement` — CEG↔value-transfer linkage

Value transfer itself is **not** a CEG primitive — it rides external rails (USDC on Base via x402, keyed to the federation signing key under the **Identity = Wallet** principle). The `settlement` primitive is the **optional, privacy-scoped attestation that *links* a federation action to its off-stack settlement**. So a paid relationship (paid stream / tip / subscription / paid `event_listing` / compute-job) can be federation-auditable *or* privately recorded, producer's choice. **CEG records that a settlement happened and binds it to what it paid for; the chain settles the value.** Clean separation of concerns, with autonomy as the default: privacy first, auditability opt-in.

**Why this is in CEG's lane (and why it's optional):** the linkage is a *trust fact* ("is this a real / authorized / paid relationship?"), exactly what consumer policy composes over. CEG already has every needed primitive, so this is composition, not invention.

**Two admitted shapes (parallel to `consent_record` [CC 3.3.5](#3.3.5)):**
- **Primitive:** a bare `scores` on a `settlement:*` dimension against the paid Contribution (the common case).
- **Ceremony:** the `settlement` subject_kind envelope when an explicit receipt record is wanted.

```
settlement {
  settled_action_ref: row_id // the federation action this paid for, named in refs
    // under the also role cites (CC 2.6.1.3)
    // (or via subject_key_ids / topical_relation:settles)
  rail: string // open vocab; e.g. "base:usdc", "stellar:usdc", "x402"
  settlement_ref: string // chain tx hash / x402 receipt id — cited the way
    // evidence_refs[] cite a SHA blob (CC 5.3.2): a settlement
    // is just another evidence reference
  amount_commitment: Option<string> // cleartext "12.50" (public case) OR a hash/range
    // commitment (private/selective-disclosure case)
  settled_at: ms_time // POSIX milliseconds
  // visibility via the envelope cohort_scope: default the narrowest cohort holding payer and payee;
  // `federation` opt-in for transparency (e.g. creator revenue, DAO treasury flows)
}
```

**What a settlement row proves:** it is the signer's own claim that it settled `settlement_ref`, and no oracle is needed to read it. No row of this document ties a federation key to the wallet that emitted the transaction. So that `tx` came from the signer, and that it was for action X, both stay the signer's claim. The payee MAY counter-attest (`scores` on `settlement:received:*`), and that counter-attestation is the receipt.

**Privacy is the default, auditability is opt-in.** Visibility rides the existing gradient. The default is `cohort_scope` at the narrowest cohort holding payer and payee (the CC 5.2 structural-invisibility discipline applies — no holding-claim leak). `cohort_scope: federation` is opt-in. Amounts MAY be committed rather than cleartext. Viewing-key / ZK selective disclosure composes later without a wire change. This matches "configurable-privacy-by-default" — the federation log is **not** a public payment trail unless the producer chooses it.

**Lifecycle**: `withdraws` against a `settlement` is forward-only (it does not un-happen the on-chain settlement — leaving doesn't un-pay, parallel to `location_proof`); a *disputed* or *refunded* settlement is a new `settlement` / `scores` referencing the original via `supersedes` or `topical_relation`. CEG never reverses value — it only records the subsequent state.

**1+4 preserved** — rides `scores` + subject_kind discriminator ([CC 3.3](#3.3) mechanism); `settlement_ref` rides the existing `evidence_refs[]` external-reference pattern; visibility rides existing `cohort_scope`. Fourteenth path ([CC 1.7](part_1_foundation.md#1.7)) — the wire format expresses **commerce-relationship auditability** (the receipt, not the rail) as composition, closing the last form of internet traffic from the completeness audit.

#### 3.3.10.1 `ledger` — In-grammar ledgers: owner-serialized content, cohort-witnessed conservation

The [CC 3.3.10](part_3_the_namespace.md#3.3.10) prohibition stands untouched: **CEG carries no conserved balance as substrate state, and value transfer rides external rails.** What this section admits is compatible with that stance: a **ledger as in-grammar *content***. The total order lives in the ledger's own hash chain, signed by its single owner, never in the grammar. Conservation is a deterministic fold the cohort verifies byte-equal, exactly as it verifies a governing tally (the [CC 5.4.6](part_5_transport_substrate.md#5.4.6) occurrence-invisible ballot machinery extended to value). The substrate never orders, reverses, or enforces an entry; it notarizes. What admits this at all is the [CC 3.2](part_3_the_namespace.md#3.2) single-owner invariant: single-writer asset transfer needs no consensus. The real exclusions stand on their own legs: cross-cohort history-completeness against [CC 5.2](part_5_transport_substrate.md#5.2) structural invisibility, equivocation detection against the [CC 5.4.5](part_5_transport_substrate.md#5.4.5) rate-hiding witness, permanence against [CC 6.1.2.1](part_6_the_coherence_mathematics.md#6.1.2.1) descent. That is why this section stays **in-cohort, witness-anchored, checkpointed**, and a *global* conserved ledger remains inadmissible.

**The nine clauses (normative).**

1. **Binding.** One ledger per `(steward-bound identity, unit, standard_version)`; `ledger_id` derives deterministically from the triple. Two ledgers claiming one triple are contested, and neither counts while both stand. No parallel books within the claim's scope.
2. **Entries.** Dense `u64` sequence, prev-hash chain, the owner's signature. Kinds: `credit`, `debit`, `transfer` (carrying counterparty `ledger_id` + matching reference). An entry is a monotonic fact — forward-only, never reversed; a dispute or refund is a new entry referencing the old ([CC 3.3.10](part_3_the_namespace.md#3.3.10) lifecycle: leaving doesn't un-pay).
3. **Owner serialization.** A ledger is owner-serialized: the owner's key is the one writer, and a `delegates_to` edge ([CC 2.4.1.2](part_2_the_grammar.md#2.4.1.2)) confers no write on a ledger. Two owner-signed entries at one sequence number ARE a fork, by definition.
4. **Head anchoring — the witness obligation.** Heads MUST be committed to the [CC 5.4.5](part_5_transport_substrate.md#5.4.5) per-community witness chain at a declared cadence; the cadence IS the equivocation-exposure window and MUST be stated, never implied zero. Witnessing is a protocol obligation, not a courtesy: voluntary out-of-band gossip is not an anchor.
5. **Checkpoints.** A co-witnessed balance snapshot at sequence N supersedes the detail below it (`supersedes`). The witness is no second signer: the checkpoint names its witness-chain entries in `refs` under the `also` role `ack`. History below the latest witnessed checkpoint MAY descend per the [CC 6.1.2.1](part_6_the_coherence_mathematics.md#6.1.2.1) aggregation pyramid; the head and latest checkpoint MUST stay above the noise floor. Conservation is provable from the latest checkpoint forward. No descent exemption is minted — the O(log T) retained-floor shape applied to money, and a bounded-detail, durable-summary retention shape besides.
6. **Promotion.** Promotion to cohort visibility MUST carry the compliance proof: chain validity from the latest witnessed checkpoint to the promoted head. Visibility rides `cohort_scope`; amounts MAY be committed rather than cleartext with selective disclosure later ([CC 3.3.10](part_3_the_namespace.md#3.3.10) already provides this; the shipped precedent is the viewing-key pattern).
7. **The conservation fold.** Pure, deterministic, integer-only, byte-equal across members — the [CC 6.1.6](part_6_the_coherence_mathematics.md#6.1.6) contract discipline. Matched `transfer` pairs sum to zero; an unmatched or mismatched pair is FLAGGED, never merged away. The fold is a computation members verify, not a primitive the substrate enforces — determinism is what makes a violation **transferable evidence** any member checks without trusting the accuser (the [PeerReview](https://peerreview.mpi-sws.org/) role of reference replay).
8. **Equivocation.** A proven fork — two owner-signed heads at one sequence number, or a head contradicting a witness-anchored ancestor — is evidence for the adjudication plane against the posted stake ([CC 2.4.2](part_2_the_grammar.md#2.4.2)) via `slashing:*` ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)). A fork NEVER fires `slashing:*` alone (the [CC 3.3.12](part_3_the_namespace.md#3.3.12) `age_assurance` discipline, same shape): adjudication distinguishes equivocation from honest stale-state recovery. To make that distinction cheap, a writer MUST re-sync its head from the witness chain after any restore, before writing — the cohort's witness chain is the owner's recovery oracle. A punishment scheme that cannot make this distinction hurts honest participants restoring from stale backups; the distinction is available here because the witness set is cooperative, not adversarial.
9. **Non-claims.** NOT claimed: atomicity (the [CC 1.7](part_1_foundation.md#1.7) trustless-atomic-swap falsification target is untouched — accepting payment is trusting punishment-backed accountability, the 1+4 bet); ledger privacy among members (accountable, not anonymous — the reverse-quorum discipline); cross-cohort conservation. At trust boundaries the rail settles ([CC 3.3.10](part_3_the_namespace.md#3.3.10), unchanged); the sanctioned cross-boundary shape is **in-cohort netting with periodic net settlement on the rail**.

**1+4 composition** — no new attestation_type, no new envelope field. Rides `scores` on the `ledger:*` dimension family (`ledger:head:{unit}:v1`, `ledger:checkpoint:{unit}:v1`, `ledger:promotion:v1` — the version tail is the [CC 3.1.7](part_3_the_namespace.md#3.1.7) R3 rule; registry rows at [CC 3.1.3](part_3_the_namespace.md#3.1.3)). Rides the subject_kind ceremony where an explicit record is wanted (the `settlement` precedent above), chain blobs via `evidence_refs[]`, checkpoint supersession via `supersedes`, visibility via `cohort_scope`. The [CC 1.7](part_1_foundation.md#1.7) lockdown holds.

**Credit limits (normative).** Where a ledger extends credit, the limit is governed by the community's `consensus_protocol`, informed by demonstrated capacity rather than collateral; the [CC 4.5.4](part_4_composition_governance.md#4.5.4) named-moderator invariant is the hook for that governance, never a substitute for it.

**One kernel, bounded siblings (informative).** Nothing in this section claims a famous open problem: the roster vote is not the secret civic ballot, the cohort tab is not anonymous transferable cash, member-relay fan-out is not a CDN. Each is the *club-bounded* sibling of its famous problem — bounded exactly where the famous problem is hard (open membership, secrecy among members, atomicity, global scale), with each bound a stated non-claim. What the three share is the kernel doing its one job three times: an agreed roster with agreed deterministic state, invisible to outsiders — the [CC 5.4.6](part_5_transport_substrate.md#5.4.6) two-plane construction. The novelty budget is spent once, on the kernel.

### 3.3.11 `inter-content` — Inter-content + relation prefixes
**Owning component**: NodeCore — registry rows at [CC 3.1.9](part_3_the_namespace.md#3.1.9) (content-ingestion families), per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1.

| Prefix | Description | Polarity |
|---|---|---|
| `news:*` | News-content claims; publisher-attested + time-decaying + fact-checker composition. | signed |
| `encyclopedia:*` | Encyclopedia-content claims; editor-consensus + revision chain. | signed |
| `chat:*` | Chat-content claims (quality / participant-trust / context). | signed |
| `blog:*` | Blog-content claims (author-credibility / topic-domain). | signed |
| `topical_relation:{kind}` | **Open vocabulary** inter-content relationship edges. Canonical kinds: `references`, `corrects`, `supersedes_article` (distinct from the structural primitive `supersedes`), `see_also`, `disambiguates`, `translation_of`, `replies_to`, `comments_on`, `cites_source`, `rsvps`, `vod_of`. New `{kind}` values are documentation-only registry entries (no CC 4.5.1 amendment needed). | enumerated |

**Composition note — threads, replies, comment trees**: NodeCore's `chat_message` rows, each reply naming its message in `refs.answers`, compose into arbitrary thread graphs (microblog threads, forum comment trees, chat conversations, channels). No new structural primitive is needed; thread traversal is consumer-side composition over the existing edge set. Same shape for blog-post comment threads via `topical_relation:comments_on` + nested `replies_to`.

**Replies and reactions (normative).** A reply is a `chat:message` row whose `refs.answers` names the message it replies to. A reaction is a `chat:reaction` row under the open `chat:` family: its body is sealed as a message's is, and its `refs.answers` names the message. Its author takes it back with `withdraws`. How a client threads replies is the client's choice. In the earlier form ([CC 8.11](part_8_appendices.md#8.11)) the same references ride as payload members.

### 3.3.12 `namespace-multimedia` — Multimedia dimension families
**Owning component**: NodeCore — `content_class` / `cw_class` / `content_rating` are catalogued at [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) and the five media-type families at [CC 3.1.9](part_3_the_namespace.md#3.1.9) (content-ingestion families), per [CC 3.1.7](part_3_the_namespace.md#3.1.7) R1; `age_assurance:*` is Verify's ([CC 3.1.2](part_3_the_namespace.md#3.1.2)).

The first three families are **open vocabulary** per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis-vocabulary discipline; canonical kinds named here, additions via documentation-only registry entries. `age_assurance` is closed, as its row states.

| Prefix | Description | Polarity |
|---|---|---|
| `content_rating:{scheme}:{rating}` | Multi-scheme content rating. `{scheme}` ∈ `mpaa` (G/PG/PG-13/R/NC-17), `bbfc` (U/PG/12/15/18), `pegi` (3/7/12/16/18), `esrb` (E/E10+/T/M/AO), `ifco`, `csm` (Common Sense Media), or `operator:{operator_id}` for operator-defined rubrics. Polarity carries certifier confidence; not a slashing input. | signed |
| `content_class:{class}` | Mechanism-descriptive content classification. `{class}` open vocabulary; canonical: `film`, `short_film`, `documentary`, `art_piece`, `theatre`, `performance`, `news`, `educational`, `entertainment`, `vlog`, `adult`, `generated`, `generated_modified`, `reported`. `generated` (machine-produced) and `generated_modified` (human-origin, materially altered by an AI system) are **mandatory** where they apply, per [CC 3.4.14](#3.4.14), and — unlike the rest of this table — are not multimedia-scoped: they apply to any Contribution carrying content, text included. Distinct from `cw_class:*` (community declarations) — `content_class` is producer-declared production-class; `cw_class` is community-applied content-warning. `reported` is the one class a producer does not declare: a member of a room signs it against a row at the room's scope as the room's moderation action. It opens the 48-hour window of [CC 4.5.13](part_4_composition_governance.md#4.5.13) (the policy table's row `moderation_action`). | signed |
| `cw_class:{class}` | Community CW (content-warning) declarations. `{class}` open vocabulary; canonical: `art_cinema`, `horror`, `political`, `erotic`, `violence`, `medical`, `nsfw_text`. Cohort-attestable per [CC 4.4.1](part_4_composition_governance.md#4.4.1) Frickerian discipline (low-density cohort CWs not downweighted). | signed |
| `age_assurance:{level}:{band}:{version}` | Witness-reserved age-assurance attestation ([CC 3.1.2](part_3_the_namespace.md#3.1.2) row; rules at [CC 3.4.11](part_3_the_namespace.md#3.4.11)). `{level}` ∈ `provider` \| `government` (closed; `self` is refused here); `{band}` ∈ `minor` \| `adult` \| `under_13` \| `13_15` \| `16_17` (closed — the [CC 3.4.13](part_3_the_namespace.md#3.4.13) Q1 finer bands spelled as the substrate's `AgeBandFine`; `unknown` is a consumer's fail-secure *resolution*, never a wire token); canonical `{version}` = `v1`. **There is no `self` level on this prefix** — the self rung is the subject-signed `age_self_declared:band:{band}:{version}`, which carries a band only. A `provider` / `government` rung carries no further qualifier in the dimension: the shapes of [CC 3.4.11](#3.4.11) are the only ones registered. Misdeclaration NEVER fires `slashing:*` alone — `moderation:age_assurance_misdeclaration` is the adjudication path. | signed |

Media-type prefix families per `external_content` sub_kind:

| Prefix | Description | Polarity |
|---|---|---|
| `image:*` | Image-content claims (per `external_content:image` sub_kind). | signed |
| `audio:*` | Audio-content claims (per `external_content:audio` sub_kind). | signed |
| `video:*` | Video-content claims (per `external_content:video` sub_kind). | signed |
| `film:*` | Film-content claims (per `external_content:film` sub_kind). Distinguished from `video:*` by distributor attestation chain. | signed |
| `model_3d:*` | 3D-content claims (per `external_content:model_3d` sub_kind). | signed |

### 3.3.13 `external_content` — external_content sub_kinds

Foundational sub_kinds:

| sub_kind | Use |
|---|---|
| `encyclopedia_article` | Wikipedia-shape; editor-consensus + revision chain via `supersedes`; indefinite `valid_until` |
| `news_article` | Publisher-attested; time-decaying; corrections via `recants` + `topical_relation:corrects` |
| `accord_data` | Cosigned by a group under its declared protocol ([CC 3.3.4](#3.3.4)); no accord holder signs it, since accord authority signs nothing outside the enumeration of [CC 4.2.1](part_4_composition_governance.md#4.2.1) |
| `local_data` | User-private; always `cohort_scope: self`; promotable via [CC 4.4.3.14](part_4_composition_governance.md#4.4.3.14) |
| `chat_message` | Conversational message imported from a chat, messaging or microblog platform (or custom). Reply chains form via `refs.answers` ([CC 3.3.11](#3.3.11)), as `topical_relation:replies_to:{target_message_entity_key_id}` (no new primitive). Default cohort_scope tighter than articles (`self` / `family` / `community` / `affiliations`). `valid_until` typically set; consumer policy SHOULD downweight chat in cross-cohort aggregation given privacy sensitivity. **This is the slot microblog content rides** — no separate microblog sub_kind needed. |
| `blog_post` | Single-author commentary imported from single-author publishing platforms and personal blogs. Distinct from `news_article` (no publisher editorial), from `encyclopedia_article` (no peer-consensus), from `chat_message` (long-form). Comments on blog posts are separate Contributions (typically `chat_message`) citing the post via `topical_relation:comments_on`. |

Multimedia sub_kinds:

| sub_kind | Use |
|---|---|
| `image` | Photo, illustration, screenshot, infographic, meme. Source struct carries dimensions, format, AI-generation disclosure (EU AI Act Art. 50), mandatory `alt_text` accessibility metadata, license info. |
| `audio` | Music, podcast, lecture, audiobook, generated audio. Source struct carries codec, duration, sample rate, optional `transcript`, AI-generation disclosure, license info. |
| `video` | General video — vlog, social, screen recording, tutorial. Source struct carries codec, duration, resolution, mandatory `captions` reference, AI-generation disclosure, license info. |
| `film` | Cinematic / art-bearing video; distinguishable from `video` by `content_class` + distributor attestation chain. Same Source struct as `video` + festival / distribution metadata. |
| `model_3d` | Three-dimensional content — `gltf`, `usdz`, `fbx`, `gaussian_splat`, `NeRF`. Source struct carries vertex/triangle counts, bounding-box, mandatory `description` accessibility metadata, license info. `format` is the IANA `model/*` type where one is registered; FBX and splat containers have none (field-set block below). |
| `live_stream` | Real-time streaming surface. **Shape: HLS / CMAF over fragmented MP4 (RFC 8216)**, so chunks and files share one schema. The init segment (`ftyp` + `moov`) is the per-epoch header, one sha256-addressed blob every chunk references; each chunk is one fMP4 segment (`moof` + `mdat`), independently hashable, ordered by sequence number; `codec` is stream-level, once; `EXT-X-KEY`'s "applies to every segment until the next key" is the (`stream_id`, `epoch`) model, and `EXT-X-DISCONTINUITY` is the epoch boundary that changes encoding. A realtime chunk carries its own `codec_id` and layer in its clear header, and its payload is opaque ([CC 5.3.3.3](part_5_transport_substrate.md#5.3.3.3)). Composition property: **init ‖ chunk₀ ‖ chunk₁ ‖ … is itself a valid `video/mp4`**, so a recording is attested as an ordinary `video` blob with `derived_from: stream_id`. The stream manifest is an OCI-index-shaped list of chunk descriptors, itself sha256-addressed and cited from `evidence_refs[]` with no DAG codec; SHA-256 has no tree mode, so verified streaming is manifest-of-chunk-hashes, as HLS, OCI and UnixFS all do. Stream fields: `format`, `codec`, `init_segment {digest, size}`, `epoch`, `key_id`, `sequence_start`, `target_chunk_duration_ms`, mandatory captions ref (WebVTT segments per RFC 8216 section 3.5). Chunk fields: `digest`, `size`, `seq`, `epoch`, `duration_ms`, `part_of`. |

**Multimedia Source struct — the common field set and its vocabularies (normative).** The rows above say what each Source struct *carries*; this block says what fills the slots. That way a node's ingest and every client's renderer converge on one small set of types instead of each growing its own parser list. Media is the one place a stranger's bytes are parsed by native code in the receiver's process — the platform image and container decoders run in the receiving app. The record of decoder vulnerabilities (zero-click image-decoder bugs exploited in the wild, recurring HEIF advisories, container-parser bugs) is why the type set a client renders is a **security boundary this Part owns**, not a UI preference.

- **`format` is the IANA media-type essence** (RFC 6838): lowercase, no parameters, validated against the RFC 6838 section 4.2 restricted-name grammar; in clear iff no `sealed_descriptor` is present (below). Every platform decoder API speaks exactly this string; there is no second candidate. For 3D the types are `model/gltf+json`, `model/gltf-binary`, `model/vnd.usdz+zip`, `model/vnd.usda` where IANA registers them. FBX and Gaussian-splat containers have **no** IANA type and are `application/octet-stream` with a `content_class` claim — one more reason they cannot be renderable.
- **`codec` is an RFC 6381-family identifier in its own field** — `avc1.PPCCLL`, `mp4a.40.2`, `av01.P.LLT.DD` (AV1-ISOBMFF), `hvc1.*`; Ogg codec names per RFC 7845 / RFC 5334 (`opus`, `vorbis`). The same string is what HLS `CODECS` carries (RFC 8216 section 4.3.4.2), so it flows unchanged into `live_stream`. **REQUIRED for `video/mp4` and `audio/mp4`**, in clear where the Source is unsealed and in the sealed descriptor otherwise; the receiver's render tier depends on it.
- **Not multicodec, and no CID / multihash layer.** The multicodec table names hashes, keys, addresses and IPLD codecs and has no entry for jpeg, png, gif, webp, mp4, avc, aac, opus or mp3; it cannot fill a media slot. A CIDv1 over this Part's fixed SHA-256 (`01 55 12 20 ‖ sha256`) adds only a constant tag and is derivable in one line at a content-addressed boundary. A CID over a DAG root is the hash of the root, not of the bytes, and would break the [CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11) invariant. `evidence_refs[]` stays bare sha256.
- **`size` (bytes) is REQUIRED — on every blob, not only media.** [CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11) rules it for anything `evidence_refs[]` cites; the multimedia struct inherits it. Checked before the digest: a length mismatch is a refusal without reading the whole blob, and the descriptor alone lets a receiver enforce caps and refuse a content fetch that overruns. A live stream in progress is the one descriptor without a total; its chunks and init segment each carry one.
- **The mandatory `captions` reference on `video` / `film` is the sha256 of a separate `text/vtt` blob** with its own size cap, never inline text.
- **The AI-generation disclosure uses the IPTC Digital Source Type vocabulary as its value space**: `trainedAlgorithmicMedia` → `content_class:generated`; `compositeWithTrainedAlgorithmicMedia` / `compositeSynthetic` → `content_class:generated_modified`; plus `algorithmicallyEnhanced`, `humanEdits`, `digitalCapture`, `screenCapture`, `virtualRecording`. C2PA ≥ 2.1 carries the same URIs in its actions assertion, so the disclosure interoperates with C2PA and IPTC photo metadata **without** adopting C2PA's binary manifest. That manifest is embedded in the asset and therefore changes the digest (verify-only enrichment on the node at most, later). [CC 3.4.14](#3.4.14) governs the disclosure's mandatory status; this fixes its vocabulary.

The common field set:

```
digest          sha256:<hex>   over the bytes as stored and forwarded; == evidence_refs[]
size            int            REQUIRED; checked before hashing
bytes           bstr           on a file row: the bytes digest names, as stored and forwarded; present iff size
                               is at most 16,384; never in sealed_descriptor (CC 3.1.3.4)
format          string         IANA essence (above)
codec           string         RFC 6381 family; REQUIRED for video/mp4, audio/mp4
width, height, duration_ms     layout hints; receiver re-derives from the header, never trusts for allocation
placeholder     {thumbhash}    ~25 bytes, decoded by arithmetic — the only element a UI may show before CC 5.3.2.11 has passed
name            string         display only; RFC 6266 section 4.3 sanitised; never selects a decoder or a save path
parent          id             optional; ONLY inside sealed_descriptor, never in clear: the stable id of the
                               collection:directory containing this file (CC 3.1.3.4)
content_digest  sha256:<hex>   optional: plaintext hash when digest is over ciphertext (community+ scopes, per-epoch HPKE)
derived_from    sha256:<hex>   optional: this blob is a rendition of that one
sealed_descriptor base64       optional: AEAD seal under the blob's content DEK over {name, format, codec?, parent?} (earlier-form plaintext encoding: CC 8.11.21),
                               associated data = digest; when present, name / format / codec MUST be absent in clear
```

**The sealed descriptor — in the encrypted case the description lives inside the seal (normative).** A relay, a stolen disk or a mis-widened row yields a blob's **address, size and room — never its description**. The Source struct therefore carries **`sealed_descriptor`**: the base64 of an AEAD seal under the blob's content DEK over the descriptor members `name`, `format` and, where applicable, `codec`. The encoding of that plaintext is an open encoding ([CC 2.6.1.12](part_2_the_grammar.md#2.6.1.12)), and its earlier form is [CC 8.11.21](part_8_appendices.md#8.11.21). The seal takes the blob's address `digest` as associated data so a descriptor cannot be moved between blobs. Three rules make it mechanical for every holder:

- **In clear, always required:** `size` (`u64 > 0`, checked by every holder before hashing — [CC 5.3.2.11](part_5_transport_substrate.md#5.3.2.11)), the address `digest`, the room target, `content_digest` in the encrypted two-hash case, and `placeholder`.
- **`format` and `codec` are required in clear iff `sealed_descriptor` is ABSENT.** When it is present they MUST be absent in clear, and a Source struct carrying both is refused — one description, not two. `name` never appears in clear when a seal is present. A holder distinguishes *format sealed* from *format missing* by the presence of the member, without opening the bytes; the latter is refused.
- **The sniff check ([CC 5.3.2.12](part_5_transport_substrate.md#5.3.2.12)) runs where the bytes decrypt**, by the party that opened them. A holder that cannot open the bytes cannot sniff and does not claim to; the substrate never holds a room DEK on the row plane and never renders.

**What the struct MUST NOT carry: any `safe` / `renderable` / tier bit.** Whether and how a blob renders is receiver policy computed from verified, sniffed bytes ([CC 5.3.2.12](part_5_transport_substrate.md#5.3.2.12)); a descriptor claim is never an authorisation.

**Renditions are separate blobs (normative).** An intermediary that is also the hash authority MUST NOT re-encode: it would break `evidence_refs[]`. The **sender canonicalises before hashing** — which is also what strips EXIF / XMP / ID3 / ICC — and the **node stores and forwards verbatim**. Any derived rendition (thumbnail, transcode, PDF or 3D poster) is **its own blob with its own digest** and `derived_from` naming the original.

Time-bound state-bearing sub_kinds:

| sub_kind | Use |
|---|---|
| `event_listing` | Time-bound state-bearing content — event-ticketing and RSVP platforms, calendar invites. Source struct carries `platform`, `event_id`, `title`, `starts_at` / `ends_at`, `venue` (Physical / Virtual / Hybrid), `capacity`, `ticket_grant_policy` (Open / ApprovalRequired / InvitationOnly / Paid). **Lifecycle composes from existing structural primitives** — no new wire shape: RSVPs ride `scores` from attendee `key_id` on the event's `entity_key_id`; cancellation rides `withdraws` against the event Contribution; reschedule rides `supersedes` with `differs_in: ["start_time", "venue"]`; ticket transfer rides `delegates_to` against the ticket-grant Contribution. State-transition signal rides the `event:lifecycle:{state}` dimension family ([CC 3.3.8](#3.3.8)). |

Each Source struct conforms to a sub_kind-specific schema the owning component publishes; CEG documents the slot, NodeCore documents the per-sub_kind field shapes.

**The AI-generation disclosure named in the multimedia rows above is mandatory, not descriptive** — see [CC 3.4.14](#3.4.14) for the normative rule, its fail-secure default, and the assistive-operation carve-out that bounds it.

### 3.3.14 `identity-claiming` — `identity:canonical_binding` — claiming a canonical-hash subject

A `subject_key_ids[]` entry MAY be a **canonical-hash** identifier — `sha256("discord:user_id:12345")`, an external-party id — rather than a `federation_keys` row ([CC 2.3.2](part_2_the_grammar.md#2.3.2)). When the real-world subject behind a canonical hash **later acquires a federation_keys identity**, it needs a wire-format way to **claim** that hash so its revocation authority (and proxy-delegation eligibility) attaches. That is the rebinding ceremony — autonomy reaching back to data that named you before you had a key.

**Shape.** A bare `scores` Contribution on the registered dimension **`identity:canonical_binding:{canonical_hash}`** — `attesting_key_id = K` (the claiming federation key), naming the canonical hash `H` as the bound subject ([CC 2.3.2.2](part_2_the_grammar.md#2.3.2.2)). **Self-asserted** (`witness_relation: self`): K declares "I am the federation identity behind H." Hybrid-signed; admitted federation-tier (it grants authority — not local-tier-eligible, [CC 5.3.2.2](part_5_transport_substrate.md#5.3.2.2) discipline).

```
scores {
  attesting_key_id: K, // the claiming federation_keys identity
  dimension: "identity:canonical_binding:{H}", // H = the canonical hash being claimed
  score: <positive>,
  witness_relation: self,
  asserted_at: <ms-time>,
}
```

**A binding is a claim, never an authority (normative).** An admitted `identity:canonical_binding` from `K` → `H` is a claim consumers weigh. The binding admits nothing by itself, and in particular it does not admit a `withdraws` from `K` against a target naming `H`. Withdrawal on an un-enrolled subject's behalf is the rule-3 proxy ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1) rule 3, [CC 4.5.3](part_4_composition_governance.md#4.5.3)), by which a node withdraws for a subject whose identity it has established out of band. The proxy attaches only after that out-of-band establishment, reaches no row on the kept list of CC 2.4.1.1, and is suspended while two bindings for the same person compete.

**Authorization is consumer-policy, not wire (normative honesty).** CEG pins the binding *shape*, NOT proof that K legitimately controls H's preimage. A binding is a *self-assertion*; a consumer weights it by whatever proof-of-control it trusts (OAuth/IdP verification of the `discord:user_id`, an out-of-band attestation, TOFU). The substrate admits the binding and records it; **the trust that K==H is composed by the consumer**, exactly as the [CC 3.3.6.2](#3.3.6.2) announce is advisory until rooted. A second key claiming the same `H` is admitted too (competing claims surface to consumer policy / RATCHET, not a substrate verdict). **1+4 preserved** — `identity:canonical_binding:{H}` is a registered `scores` dimension, not a new primitive.

## 3.4 `reservation` — Reserved-prefix enforcement

Most of the namespace is open-vocabulary — anyone may emit, and trust is composed downstream ([CC 2.7.5](part_2_the_grammar.md#2.7.5), [CC 2.7.6](part_2_the_grammar.md#2.7.6)). A small number of prefixes are reserved: only a key holding the family's duty, or standing in the family's relation to its subject, may sign them. This is integrity made structural — the few claims that would be catastrophic to forge (substrate health, capacity scores, the constitutional `accord:*`) are gated at the source. **Enforcement is normative at the substrate verify-pipeline AND at every CEG-Conforming Consumer per [CC 2.2](part_2_the_grammar.md#2.2)**.

### 3.4.1 `accord-reservation` — The `accord:*` reservation

`accord:*` is reserved to the accord's holders, whom the accord's charter fixes ([CC 4.2](part_4_composition_governance.md#4.2)). **Its leaves are closed** ([CC 3.1.7](part_3_the_namespace.md#3.1.7) R3): the rows below are the whole family, each carried as a [CC 3.1.1](part_3_the_namespace.md#3.1.1) catalogue row, and any other `accord:` leaf is `namespace_family_unregistered` — a reservation is not a namespace.

**What is distinctive is the keying, not the reservation.** This Part reserves many families — [CC 3.1.1](part_3_the_namespace.md#3.1.1) alone carries `ownership:*` and `trust:*`, and [CC 3.4.2](part_3_the_namespace.md#3.4.2)–[CC 3.4.12](part_3_the_namespace.md#3.4.12) reserve more; the generated registry is the count of record ([CC 3.1.7](part_3_the_namespace.md#3.1.7)). So `accord:*` is not *the* reserved prefix. It is the one reserved to a **closed roster slot** rather than to a role with a conferral plane. Every other reserved duty — detection, the two assurance duties, a node's reports about itself — is conferred by **delegation** ([CC 3.2](part_3_the_namespace.md#3.2) T2, [CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)) and is therefore enterable under any root. No delegation confers `accord_holder`: occupancy is fixed by the accord's own charter. That difference, and nothing wider, is why this prefix reads unlike every other reservation.

**The roster is an instance parameter.** Per the [CC 1](part_1_foundation.md) preamble reading rule, this clause is read against the **slot**, never against its current occupant. CIRIS's accord holders are who occupies the slot in this mesh; another instantiation of the form names its own, and any node leaves any instantiation's reach — CIRIS's included — by deleting one acceptance row ([CC 3.2](part_3_the_namespace.md#3.2) T3). What survives instantiation is the slot; the roster does not.

Reserved leaves:

| Prefix | Polarity | Emitter rule |
|---|---|---|
| `accord:invoke:constitutional:{halt_id}` | +1.0 only | **One accord holder's signed row** — pre-signable, fired on receipt, no vote ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)); a majority of the standing roster lifts it by `accord:lifecycle:active` ([CC 4.2.6](part_4_composition_governance.md#4.2.6)) |
| `accord:invoke:notify:{notify_id}` | +1.0 only | One accord holder's signed row ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)); UI MUST distinguish from `constitutional` ([CC 4.2.1.2](part_4_composition_governance.md#4.2.1.2)) |
| `accord:invoke:drill:{drill_id}` | +1.0 only | One accord holder's signed row ([CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)) — a drill rehearses the fire path, so it needs no more signatures than the fire |
| `accord:lifecycle` | +1.0 only | **The accord heartbeat** — wire `accord:lifecycle:v1`, frozen and genesis-signed; accord-holder self-attestation about the accord; `valid_until` refreshes on a cadence ≤ 90 days |
| `accord:lifecycle:{kind}` | +1.0 only | `active` is **resumption** from a `constitutional` halt — the [CC 4.2.1.3](part_4_composition_governance.md#4.2.1.3) invocation kind, its own signed domain; a majority of the standing roster lifts ([CC 4.2.6](part_4_composition_governance.md#4.2.6)). `confirmed` is **confirmation** of a one-holder `constitutional` halt within its fuse — a strict majority of the standing roster, one cosigned row naming the halt ([CC 4.2.1.3](part_4_composition_governance.md#4.2.1.3)); reserved as the others |
| `accord:human_dignity` | signed | No holder signs it: accord authority gives no verdict on an agent's conduct ([CC 4.2.1](part_4_composition_governance.md#4.2.1)). The leaf is listed so that the closed set names it, and a row under it is out of role |

**`accord:lifecycle` (wire `accord:lifecycle:v1`) is the accord heartbeat, not a state machine — and `accord:lifecycle:active` is the resumption kind, a different row.** The heartbeat token is frozen; its prose name is the accord **heartbeat / drill witness**. Its refresh cadence is a **freshness-windowed signal**, banded per the [CC 3.2](part_3_the_namespace.md#3.2) T4 liveness rule (0–90 green · 90–180 yellow · 180+ red) and reported on the trust surface. A lapsed refresh MUST NOT be ANDed into the validity of a root, a key, or a conferral, and a consumer MUST NOT read a stale `accord:lifecycle` heartbeat as a revocation ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Revocation rides the tombstone, `withdraws`/`recants` or supersession, and nothing else. A halt revokes no root, key or conferral: it reaches an agent's act gate and an admitted unit's effect only ([CC 3.2](part_3_the_namespace.md#3.2) T4, [CC 4.2.1.1](part_4_composition_governance.md#4.2.1.1)).

### 3.4.2 `community-location` — Community + location-event reservations

Per [CC 3.2](part_3_the_namespace.md#3.2) `community` + [CC 3.3.3](part_3_the_namespace.md#3.3.3) `location_proof` subject_kinds. The substrate-emitted hard-case kinds:

These are `hard_case` **event kinds** — the `kind` column of a hard-case event, with the target key id carried in the event's payload — spelled here with the target appended for readability. They are not prefix families: the scored dimension is `hard_case:{kind}` ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) and a substrate emits the kind, never a `hard_case:{kind}:{key_id}` dimension.

| Hard-case kind | Emitted on | Emitter rule |
|---|---|---|
| `hard_case:community_membership_change:{community_key_id}` | Substrate admits an addition or removal in the named community's roster (per the community's `consensus_protocol`; for `cohort_subkind: geographic` admission additionally requires valid `location_proof`) | The node that admitted or refused the row, holding `infra:attest` from its owner ([CC 3.4.7](#3.4.7)). A kind whose body names another party needs `infra:record_hard_case`. |
| `hard_case:community_consensus_protocol_change:{community_key_id}` | Substrate admits a `consensus_protocol` amendment on a non-entrenched community | Same. |
| `hard_case:community_consensus_protocol_violation:{community_key_id}` | A proposed community amendment concludes nothing (rule unsatisfied OR entrenched) | Same. |
| `hard_case:location_proof_resolution_violation` | Substrate REJECTS a `location_proof` Contribution with `cell_resolution > 7` per [CC 2.6.6.1](part_2_the_grammar.md#2.6.6.1) rough-only enforcement; emitted against the producer's `key_id` so operators can observe malformed-client patterns | Same. |
| `hard_case:lineage_equivocation:{lineage_key_id}` | Substrate holds two heads of one lineage at one position ([CC 3.2](part_3_the_namespace.md#3.2) T6), each holding `receipt_quorum` Receipts; the two heads are tips and fold, and both digests and both sets of Receipts ride the payload. `event_id` derived from `(kind, lineage_key_id, the two digests sorted)`, so every node's emission is one idempotent event | Same. |
| `hard_case:lineage_fork_attempt:{lineage_key_id}` | Substrate receives a head counted under the lineage's holders at that head's instant that does not descend from the receipted head ([CC 3.2](part_3_the_namespace.md#3.2) T6): recorded once per `(lineage_key_id, fork-point digest)`, no Receipt is issued for it by a service that registered the other head, and it folds as a tip; further attempts off the same point are counted, not stored | Same. |
| `hard_case:lineage_directory_reseated:{lineage_key_id}` | The holders re-seated the lineage's `transparency_services` by a later bundle on the ceremony plane because the predecessor's set could no longer reach its own quorum ([CC 3.2](part_3_the_namespace.md#3.2) T6); the carrying head is receipted by the new set and attachable only through an out-of-band anchor | Same. |
| `hard_case:community_liveness_stalled:{community_key_id}` | The named community's active founder set falls to `M` or fewer under `quorum:M/N` ([CC 3.2](part_3_the_namespace.md#3.2) T7): valid but non-admitting from this instant. Emitted by the substrate that admitted the row (or holds the `revoked_after` bound) whose crossing moved the count, `event_id` keyed on that row; peers re-derive and do not emit | Same. |
| `hard_case:community_liveness_restored:{community_key_id}` | The named community's active founder set returns to `M + 1` or more by the T7 recovery widening ([CC 3.2](part_3_the_namespace.md#3.2) T7); same emitter rule as `_stalled` | Same. |

**Placement (normative).** A `hard_case:community_membership_change` event is a row of the community it names. The node MUST place it at that community's own scope, under the community's `community_id`, and MUST NOT serve it beyond that community's audience ([CC 5.2](part_5_transport_substrate.md#5.2)). Its payload names a member and an instant, so placed wider it would publish the roster. Federation placement is for a kind that names no private cohort. So no node outside the community holds a record that a member was added or removed, and none can audit it.

Composes with [CC 3.4.3](#3.4.3) + [CC 3.4.4](#3.4.4) — part of the same substrate-self-report discipline. A row on these kinds from any other signer concludes nothing ([CC 3.4.7](#3.4.7)).

### 3.4.3 `system` — Substrate-self-report reservations (`system:*`)

`system:*` and the substrate families of [CC 3.1.3](#3.1.3) and [CC 3.1.4](#3.1.4) are a node's reports about itself. The signer is the node the row is about and holds `infra:attest` from its owner ([CC 3.4.7](#3.4.7)). One token serves the persist and edge components of a node, and the family names which component speaks. A row on these prefixes from any other signer concludes nothing.

### 3.4.4 `family-self` — Self/family membership-event reservations

Per [CC 3.3.6](part_3_the_namespace.md#3.3.6) `identity_occurrence` + [CC 3.3.4](part_3_the_namespace.md#3.3.4) `family` subject_kinds. The substrate-emitted membership-event prefixes:

These are `hard_case` **event kinds** — the `kind` column of a hard-case event, with the target key id carried in the event's payload — spelled here with the target appended for readability. They are not prefix families: the scored dimension is `hard_case:{kind}` ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) and a substrate emits the kind, never a `hard_case:{kind}:{key_id}` dimension.

| Hard-case kind | Emitted on | Emitter rule |
|---|---|---|
| `hard_case:identity_occurrence_added:{identity_key_id}` | Substrate admits a new `identity_occurrence` Contribution for `identity_key_id` | The node that admitted or refused the row, holding `infra:attest` from its owner ([CC 3.4.7](#3.4.7)). A kind whose body names another party needs `infra:record_hard_case`. |
| `hard_case:family_membership_change:{family_key_id}` | Substrate admits an addition or removal in the named family's roster (per the family's `consensus_protocol`) | Same. |
| `hard_case:family_consensus_protocol_change:{family_key_id}` | Substrate admits a `consensus_protocol` amendment on a non-entrenched family | Same. |
| `hard_case:family_consensus_protocol_violation:{family_key_id}` | A proposed amendment concludes nothing (rule unsatisfied OR entrenched) | Same. |
| `hard_case:recipient_excluded:{scope_key_id}` | Substrate fail-secure-skips a recipient in the [CC 5.2](part_5_transport_substrate.md#5.2) at-rest grant cascade. Payload: excluded recipient `key_id`, `reason ∈ {expired_occurrence, invalid_kem_key, missing_encryption_pubkeys}`, skipped Contribution's envelope ref. **Cohort-scoped: emitted INTO the affected self/family scope; MUST NOT federate beyond it** — the excluded member can audit; the federation learns nothing (CC 5.2 invisibility preserved). | Same. |

**Removal-path emission shape.** The membership-change prefix covers **both add and removal** — there is **no separate `hard_case:member_removed` kind** (it would split one event class across two prefixes for no gain). On the **removal** path the substrate emits the *same* `hard_case:family_membership_change:{family_key_id}` (and the CC 3.4.2 `community_membership_change` analog), with the payload distinguishing the direction and carrying what the forward-secrecy + audit consumers need:

```
hard_case:family_membership_change:{family_key_id} (payload)
  change_kind: "added" | "removed" // the direction (pins the removal signal)
  subject_key_id: identity_ref // the member added/removed
  cohort_key_id: group_ref // the family (or community) id
  effective_at: ms_time // the membership-change instant; on removal this is
    // the re-key epoch boundary (CC 4.4.3.22) after which the
    // removed member receives no new wrapped content
```

So the removal-time substrate signal is `change_kind: "removed"` on the existing prefix — consumers and the forward-secrecy re-key key on `effective_at`. Same shape for `community_membership_change` (CC 3.4.2) and the `identity_occurrence` removal (a `withdraws` against the occurrence; the substrate emits `family_membership_change` / `community_membership_change` where the occurrence was a member).

**Placement (normative).** A `hard_case:family_membership_change` event is a row of the family it names. The node MUST place it at that family's own scope, under the family's `family_id`, and MUST NOT serve it beyond that family's audience ([CC 5.2](part_5_transport_substrate.md#5.2)). A `hard_case:recipient_excluded` event is placed the same way, at the scope it names, and reaches that audience only. A `hard_case:community_membership_change` event is placed at its community's scope ([CC 3.4.2](#3.4.2)). Federation placement is for a kind that names no private cohort. So no node outside the cohort holds a record of the change, and none can audit it.

Composes with [CC 3.4.3](#3.4.3) — these are part of the same substrate-self-report discipline. A row on these kinds from any other signer concludes nothing ([CC 3.4.7](#3.4.7)).

### 3.4.5 `capacity-score` — Self-emission polarity — who may speak about whom

This entry says who may sign a row about whom in the families reserved by the attester's relation to the subject. It holds, among other things, consent before scoring, the composition-context rule and the conditions on calling a redaction a boundary.

Some families are reserved not by *role* but by the attester's **relation to the subject**. The relation runs in both directions, and the direction is the rule: a verdict about you must not be yours; a record of your own reasoning, consent, ownership or configuration must not be anyone else's ([CC 2.7.5](part_2_the_grammar.md#2.7.5)).

| Prefix | Emitter rule | Why |
|---|---|---|
| `capacity:*` ([CC 3.1.8.1](part_3_the_namespace.md#3.1.8.1)) | **Anti-self** — `attesting_key_id` MUST NOT equal `attested_key_id` — **and consent-before-scoring**. At federation tier the subject MUST hold a live grant whose `scope` covers the gate's need, `analyze:capacity` ([CC 3.3.1](part_3_the_namespace.md#3.3.1)), addressed to the scoring community. A grant is addressed by its own placement: a composer holds it only where it is in that row's audience ([CC 5.2](part_5_transport_substrate.md#5.2)), and no member names a scorer. A `capacity:*` row MUST name that grant in `refs`, under the also role `cites`. A row naming no grant is malformed and is refused at the door, so no score about a person is kept without a consent to point to. A row naming a grant waits for it. Where the grant held is not live for that subject and scope, the row concludes nothing: it is not served and counts in no answer. Family-scoped: the second condition binds `capacity:*` only — the role-gated abuse-response families (`detection:*`, `moderation:*`, `slashing:*`) are unchanged, because an abuser never consents to the response to their abuse. | The agent's own capacity score is never fed back into the agent's own context, so the score never steers the agent it measures (anti-Goodhart); and a reputational verdict about a subject's capacity is *consensual reputation*, minted only over a subject who granted analysis. |
| `trace:*` / `trace_summary:*` ([CC 3.1.5](part_3_the_namespace.md#3.1.5)) | **Pro-self** — `attesting_key_id` MUST be a member of `subject_key_ids`. Third-party emission on the namespace is REQUIRED to be refused. A row failing this, or failing the exactly-one-of inline-`trace`/`manifest` shape and the `trace_manifest:v1` field constraints at [CC 3.1.5](part_3_the_namespace.md#3.1.5), is refused with `federation_trace_dimension_invalid`. | A trace records its own producer's reasoning; a trace someone else minted about you is a claim, not a trace. The exact inverse of the `capacity:*` rule above. |
| `consent:*` ([CC 3.1.5](part_3_the_namespace.md#3.1.5) / [CC 3.3.1](part_3_the_namespace.md#3.3.1)) | **Per-leaf emitter class**, as pinned in the [CC 3.3.1](part_3_the_namespace.md#3.3.1) *Emitted by* column and resolved by the [CC 3.4.7](part_3_the_namespace.md#3.4.7) **longest-pattern** rule: `consent:state:granted` / `consent:state:revoked`, `consent:scope:*`, `consent:stream:*` MUST be emitted by a `subject_key_id` of the target Contribution or a `delegates_to` chain rooted at one; `consent:partnership_grant` by the granting user as `attesting_key_id`, its `subject_key_id` naming the partner ([CC 4.4.3.20](part_4_composition_governance.md#4.4.3.20)); `consent:deletion_sla:*`, `consent:deletion_complete`, `consent:partnership_accept`, `consent:replication:*` by the producer/granting key; `consent:decay:*` by **the party running the decay protocol** — for the CIRISAgent 90-day protocol its consent module, a self-report under [CC 3.4.5.1](part_3_the_namespace.md#3.4.5.1), never the substrate (stated once at [CC 3.3.1](part_3_the_namespace.md#3.3.1) and here). **`consent:state:expired`** is signed by the node that holds the grant and saw it lapse, under `infra:attest` ([CC 3.4.7](#3.4.7)). `consent:state:expired` is matched by its own three-segment pattern, which is strictly longer than `consent:state:` and therefore governs — this row and [CC 3.3.1](part_3_the_namespace.md#3.3.1) state one rule, not two. A `consent:` leaf that [CC 3.3.1](part_3_the_namespace.md#3.3.1) does not catalogue with an emitter class MUST be rejected. | Consent governs routing. An emitter class that is open by default is a transmission principle anyone may forge. |
| `ownership:*` ([CC 3.1.1](part_3_the_namespace.md#3.1.1)) | **Owner-only** — `attesting_key_id` MUST be the live owner of `attested_key_id` under the [CC 3.2](part_3_the_namespace.md#3.2) purpose-filtered `owner_of`, which resolves to at most one key. The single exception is the [CC 3.2](part_3_the_namespace.md#3.2) recovery path, which rides `withdraws` + `wa_adjudication_ref` and never a fresh `ownership:*` emission. | The owner's signature *is* the claim of ownership; a third party asserting your responsible party is a seizure by attestation. |
| `config:{scope}` ([CC 3.1.9](part_3_the_namespace.md#3.1.9)) | **Self-or-owner** — `attesting_key_id` MUST be `attested_key_id` or its live `owner_of`. | A node's running configuration is a self-report; a third-party assertion of what you are running is a rumour. |
| `trust:*` ([CC 3.1.1](part_3_the_namespace.md#3.1.1)) | **Edge-source-only, per job.** These ride `delegates_to` rows, not `scores`, and are enforced under the same discipline by the [CC 3.4.7](part_3_the_namespace.md#3.4.7) scope sentence. On a `delegates_to` row the **source** of the edge is `attesting_key_id` and its target is `attested_key_id`. A root's charter is the `charter` member of its bundle, and it moves only by a later bundle ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)). No row is a charter: a row bearing `trust:charter:v1` gives no root and no standing. `trust:confers:v1` (root → subject) is a row counted over the holders of the bundle in force at a strict majority, naming that bundle in `refs.head` ([CC 3.2](part_3_the_namespace.md#3.2) T2). The granting root is read from the verified signers and the bundle they name, never from a field. So a grant signed by `A1` and counted over the accord's holders is the accord's grant, and one signed by `A1` alone is no grant. `trust:accepts:v1` (owner → root) MUST carry the **accepting party** as `attesting_key_id`. That party is the person who accepts, signing with any live key of their roster ([CC 3.2](part_3_the_namespace.md#3.2) T3), a key with no owner for itself, or an authority's set for that authority's own edge ([CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). The holders of a root MUST NOT emit an acceptance edge for another party. A row failing its job's rule is rejected at admission, not scored down. A `trust:confers:v1` row is counted ([CC 2.6.1.9](part_2_the_grammar.md#2.6.1.9)), and a `trust:accepts:v1` row is authored. | Without this rule nothing binds `trust:*`, and any key may mint a grant *as a root* or manufacture another party's acceptance — which would defeat the [CC 3.2](part_3_the_namespace.md#3.2) T3 one-row un-trust lever, since the deletion the owner makes would be re-created by the root. A grant is the holders' counted act and an acceptance is a person's own; neither half may be authored by the other party. |

**A node's refusal of a peer (normative).** A node's refusal of a peer is its own `config:admission` row, whose `body` MAY carry `refused_peers`, a set of identity references the node refuses rows from. That row is a statement about the node, and never a verdict on the peer.

**A node's configuration leaf is one slot (normative).** A node's `config:{scope}` leaf is one slot under [CC 2.7.7](part_2_the_grammar.md#2.7.7). Concurrent claims on it by the node and its owner both count or neither does, and a later row naming both decides. Where the two undo each other, the owner's settles, since the owner can end the node's binding ([CC 2.7.7](part_2_the_grammar.md#2.7.7) rule 5). The node, as the row's subject, MAY withdraw its owner's row about it. A node's own row exercises no standing and names no head. An owner's row about its node is signed under the owner-binding and names it in `refs.head` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

Every rule above is evaluated by the [CC 3.4.7](part_3_the_namespace.md#3.4.7) enforcement discipline (substrate admission, consumer re-check, producer obligation).

##### Consent before scoring, and the read boundary (normative)

**Status.** Three rules bind a conformant implementation: the anti-self **emission** rejection above; the **consent-before-scoring admission gate** (family-scoped, community-addressed, federation-tier); and the **composition-context rule** below, which governs the read boundary. *"An agent may read the rows filed about it, never the composed outputs"* is not a substrate read rule, for four reasons, each independently sufficient.

**(1) The categories are not disjoint.** CC requires composed outputs to be *filed as rows*. [CC 3.1.8.1](part_3_the_namespace.md#3.1.8.1) makes `capacity:composite` (`min` over the five factors) a normative `capacity:*` emission, and `moderation_track_record:{community_key_id}` is a named composition riding `scores`. So a rule reading "rows yes, compositions no" has no referent, and `min` compounds it (the composite IS the weakest factor's score; its mere existence certifies all five factors live).

**(2) The retained fields contain the withheld quantity.** `score` and `confidence` are REQUIRED envelope members on every result that is not indeterminate ([CC 2.1](part_2_the_grammar.md#2.1)), so the redaction is a field-level projection inside a visible row — inexpressible in the row-granular [CC 5.3.2.9](part_5_transport_substrate.md#5.3.2.9) read model. The `confidence_floor` predicate filters on the withheld field itself, so a bounded binary search recovers a per-attester weight exactly.

**(3) Redaction and verifiability are exclusive.** The omit rule of [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2) binds the as-received member set; a score-redacted row is unverifiable, and a subject that cannot verify what is filed about it is *structurally* less able to contest it.

**(4) The gate has no enforceable operand.** `identity_type` is self-asserted, set-valued, and optional at the read surface (no caller → the broad tiers are readable anyway). [CC 3.2](part_3_the_namespace.md#3.2) makes a steward-binding MANDATORY for every scored agent, so a class-keyed rule does not withhold the band — it relocates it to the agent's owner, which [CC 1.13.2](part_1_foundation.md#1.13.2) forecloses.

**Consent gates scoring, never accountability (normative — a necessity relation, not a consent condition).** A subject that declines analysis cannot be scored. Its `capacity:composite` is undefined and MUST NOT be emitted. No gate requires a capacity verdict ([CC 3.1.8.1](#3.1.8.1)), so no function is indispensable to a `capacity:*` score. A service MUST NOT condition any function on the `analyze` grant; bundling the grant into a function voids it. (Conditioning service on consent to unnecessary processing invalidates the consent — GDPR Art 7(4)/Recital 43, EDPB Op. 08/2024, CJEU C-252/21 *Meta*.)

**The composition-context rule (normative).** The anti-Goodhart property binds where the gradient attaches — the **inference loop**, not the read surface. A CEG-Conforming Consumer MUST NOT place into any automated inference loop that selects a party's next action:

- (a) any `scores` row whose `subject_key_ids` include that party,
- (b) any aggregate, `ConfidenceBand` or `ComposedVerdict` over such rows, or
- (c) any threshold such a row was judged against.

The rule is **uniform**: it names no `identity_type` and no class of party — it binds an operator's automated tuning pipeline exactly as it binds an agent's context assembly. It therefore confers no privilege, passes the [CC 4.5.1](part_4_composition_governance.md#4.5.1) swap test as drafted, and carries no declared-asymmetry register entry. It reaches the mechanism the axiom is about — directional pressure in a maintained feedback loop — and not the party.

**Enforcement is by trace audit, never by refusal (normative).** A conforming consumer MUST tag every context item with `(dimension, subject_key_ids)` provenance and MUST be able to demonstrate over the [CC 3.1.5](part_3_the_namespace.md#3.1.5) `trace:complete:v1` record that no item violates the rule. An absent provenance tag is non-conformance, not a passing audit. **The constraint is a propagating label, not a point check**: a value *derived from* a self-subject `capacity:*` row inherits the constraint. The trace audit MUST verify label propagation through derivation, not merely the absence of a direct read in the loop. **No substrate read gate may be claimed as the enforcement point:** a deployment MUST NOT claim conformance on the basis of a caller-versus-subject comparison at the read surface. No read rule redacts `capacity:*` from any party the [CC 5.3.2.9](part_5_transport_substrate.md#5.3.2.9) scope gate admits.

**If a deployment redacts anyway (conformance conditions).** A deployment MAY redact a composed output as local policy, but MUST NOT call it a boundary unless all four hold:

- (i) **input closure** — no read served to the redacted class permits recomputation of the withheld value, via an explicit projection dropping `weight` and the `score`/`confidence` envelope members from every handle including any ungated log walk;
- (ii) **no predicate on a redacted field** — a filter whose operand is withheld MUST be refused, never silently applied;
- (iii) **the marginal-pinning check** — a linear program over the retained-field marginals, constrained by each retained dimension's declared polarity and range, MUST show the feasible band set has cardinality ≥ 2. A corpus that pins is not redacted, and a single-polarity dimension pins by its name alone;
- (iv) **verifiability preserved** — the subject retains a means to verify what is filed about it.

These are **not jointly satisfiable on this wire**, which is why the rule above is drawn where it is. **Two leaks are conceded, not closed:** `contributor_count` / `age_of_head` are recomputable from any row list and an empty list pins `InsufficientWitnesses`; and `WellEstablished` reachability is visible as row existence. Neither is closable without withholding row existence, which is the contestability surface.

**Disposition of the CC 3.1.2 verification families under this rule (per family).** None of the eleven verify-owned attestation families is consent-gated, each for a stated reason on the consensual-reputation / integrity-and-abuse-response line.

- **Self-reports** (`attestation:self_verify`, `hardware_custody:{platform}`) are pro-self statements about the emitter itself — there is no third-party data subject to consent.
- **Artifact-integrity verification** (`attestation:hardware_rooted`, `attestation:registry_consensus`, `attestation:license_validity`, `attestation:agent_integrity`, `provenance:slsa:{level}`, `provenance:build_manifest:*`, `provenance:skill_import:{source}`, `cert_validity:{authority}`) scores builds, manifests, licenses and certificates — not a subject's conduct or capacity; integrity checking is the trust precondition, and a forger never consents to verification.
- **`rollback_detected:{revision_field}`** is an adversarial detector (−1-only polarity), on the abuse-response side of the line by construction.

The three log families are retired, and a row of one of their names is refused ([CC 3.4.10](#3.4.10)). A Transparency Service's Receipt carries the proof ([CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11)).

Consent-before-scoring binds the family that judges *agents* — `capacity:*` — never the families that verify *artifacts*.

**What remains true regardless.** Whether a `capacity:*` score is *correct* is answered by recomputability and by the in-pipeline constraint diversity of [CC 3.1.5.1](part_3_the_namespace.md#3.1.5.1)–[CC 3.1.5.3](part_3_the_namespace.md#3.1.5.3), not by the identity of the attester set. An emitter-standing model ("who has earned the right to score") is rejected, because it would make the substrate rule on worthiness and the substrate never adjudicates.

#### 3.4.5.1 `self-report-route` — How a self-report reaches a peer, and what a peer owes it (normative)

A self-report is admissible by the rules above. Three further questions decide whether it is ever *useful* to anyone else.

**1. Scope is per-row; a family is not scope-pinned.** Nothing in this document pins `config:*` — or any self-report family — to a `cohort_scope`. The [CC 3.1.9](part_3_the_namespace.md#3.1.9) row constrains the **subject** (*"only ever about the emitting node"*); `cohort_scope` is a **different axis**, chosen per envelope by the emitter under the [CC 1.13.3.4](part_1_foundation.md#1.13.3.4) smallest-scope default. The two are distinct axes. Two consequences follow. A leaf whose content is exactly what structural invisibility protects — `admission` (admin key ids), `transport` (bootstrap peers, peer sideband) — MUST be emitted at `self`. A leaf that is a bare operational condition about the emitter, such as `load` ([CC 4.2.1.4](part_4_composition_governance.md#4.2.1.4)), carries no secret. Such a leaf MAY be emitted at the **smallest scope that reaches the peers which route to it** — never federation by reflex, and federation only for a node serving the commons. The dilemma *"either compliant and unreadable by peers, or federation-scoped and in breach"* is therefore false: the `self` rule for **sensitive** config rows is not a family-wide invariant.

**2. An emission grant is never an input to a receiver's trust set (normative).** `infra:attest` — *"vouch as the delegator's infrastructure"* — confers authority to **emit**, and confers **no right to be believed**. A grant issued by *my* owner cannot bind *your* composer ([CC 2.7.1](part_2_the_grammar.md#2.7.1)). A delegation that could add its holder to a stranger's trust set would be authority laundering, and the [CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3) rule that neither party may assert the other's relation applies here in the same shape. So the correct posture for an unpinned peer's self-report is **admissible but unweighted**. A consumer MAY weight that self-report from a relationship it already holds: a peer the consumer replicates from is one whose claims *about itself* it has already decided to accept at some weight. That weighting is [CC 4.4](part_4_composition_governance.md#4.4) consumer policy, never a number this document sets. **Anyone may claim anything; absent trust or consent, a claim reaches no one but its author.** The route a self-report actually travels is therefore the consent-gated attestation plane, not a new namespace. A self-report moves to a peer by the rule of [CC 5.2](part_5_transport_substrate.md#5.2) and [CC 2.7.5](part_2_the_grammar.md#2.7.5): the peer is in the row's audience, and the peer pulls it, it is required for the peer, or the producer's consent grant covers it. The missing "route" was never a family; it is consent plus trust, which the grammar already has.

**3. A renewal supersedes; composition counts subjects, not rows (normative).** A self-report that renews to stay current MUST carry `supersedes` ([CC 2.4](part_2_the_grammar.md#2.4)) against the row it replaces. The live set is thereby **one row per `(subject, scope, leaf)`**. A composer weighting self-attestations by live count MUST therefore count **distinct subjects**, never distinct rows. Without this, a node that renews correctly halves its own signal and a third renewal thirds it — continued pressure makes the claim quieter, which inverts the meaning of renewal. Superseding is forward-only ([CC 4.5.9.3](part_4_composition_governance.md#4.5.9.3)): it does not un-say the prior record, it ends its liveness.

**What this does not fix.** Whether a given event kind is carried on a replication plane at all is an implementation's plane set, not a rule of this document. A family that no plane carries is unreachable no matter how it is scoped, and that is a substrate gap to close where it lives.

### 3.4.6 `reservation-delivery` — Delivery-acknowledgement reservation

Per [CC 5.3.3.11](part_5_transport_substrate.md#5.3.3.11) delivery receipts. One reserved prefix for subscriber-emitted delivery acknowledgements:

| Prefix | Description | Emitter rule |
|---|---|---|
| `delivery_ack:{stream_id}` | Subscriber's signed acknowledgement that they received chunk K under the named stream + epoch. Best-effort default; opt-in for accountable streams. Validated-not-adjudicated per the [CC 1.7](part_1_foundation.md#1.7) fail-honest invariant — substrate / Verify authenticate origin + JOIN against the stream's signed `stream:head` row per [CC 5.3.3.11](part_5_transport_substrate.md#5.3.3.11), but do not compose "delivered"/"owes N" verdicts (consumer policy). An inline file publishes no head, and an ack over it is checked against the leaf. | `attesting_key_id` MUST be a current member of the community/stream the `{stream_id}` belongs to, per [CC 4.4.3.3](part_4_composition_governance.md#4.4.3.3) Policy M membership resolution. NOT substrate-self-report (distinct from CC 3.4.3 / CC 3.4.4 / CC 3.4.2 substrate emissions). |

**Composition with a Transparency Service**: a subscriber that also runs a Transparency Service signs a delivery ack as a member of the stream ([CC 4.4.3.10](part_4_composition_governance.md#4.4.3.10) Policy M). Its Receipts are a separate act.

### 3.4.7 `enforcement` — The enforcement rule (normative)

This entry says who may sign a row in a reserved family, who confers that standing, and how every node checks it.

| Reserved family | Who may sign | Duty (`delegates_to` scope) | Conferred by | Reason |
|---|---|---|---|---|
| `accord:*` | a standing accord holder, with the count the leaf's row names | none | the accord's charter ([CC 3.4.1](#3.4.1)) | `federation_accord_dimension_requires_accord_holder` |
| `transport:canonical_rebind` | the accord's holders, at the count its row names | none | the accord's charter ([CC 3.4.1](#3.4.1)) | `reserved_family_unseated` |
| `system:*` and the substrate self-reports of [CC 3.4.3](#3.4.3); `consent:state:expired` | a node, about itself or about a grant it holds | `infra:attest` | the node's owner, in the owner-binding ([CC 3.2](#3.2)) | `reserved_family_unseated` |
| the `hard_case` kinds of [CC 3.4.2](#3.4.2) and [CC 3.4.4](#3.4.4) | the node that admitted or refused the row | `infra:attest`; `infra:record_hard_case` where the body names another party | the node's owner, in the owner-binding ([CC 3.2](#3.2)) | `reserved_family_unseated` |
| `detection:*` | a detector | `infra:detect` | a root the reader trusts | `reserved_family_unseated` |
| `age_assurance:*` | an age assessor who is not the subject | `assure:age` | a root the reader trusts | `reserved_family_unseated` |
| `capacity_assurance:*` | a capacity assessor who is neither the subject nor the proposed steward | `assure:capacity` | a root the reader trusts | `reserved_family_unseated` |
| `census:partial:{class}`, `census:composite:{class}` | a serve seat of the period | `infra:serve` | a root the reader trusts | `census_partial_signer_not_seat`, `census_composite_signer_not_seat` |
| `takedown_notice:{basis}`, the legal bases | the holder of the duty over the target | `takedown` | the content's subject, or the community's authority set | `takedown_unauthorised` |
| `community:listing` | a holder of the community's `moderate` duty | `moderate` | the community's authority set | `reserved_family_unseated` |
| `moderation:{allegation_type}` | the community's moderator, who is not the subject | `moderate` | the community's authority set | `federation_delegated_scope_unauthorized` |
| `reconsideration:{grounds}`, the ruling | a reviewer | `review` | the community's authority set | `federation_delegated_scope_unauthorized` |
| `slashing:{outcome}`, `quarantine:{state}` | the holder of the slashing duty | `slash` | the community's authority set | `federation_delegated_scope_unauthorized` |
| `deferral:response:{outcome}` | a Wise Authority seated over the party | `resolve_deferral`, `resolve_deferral:{domain}` | the deferring party; for an agent, its steward ([CC 4.3](part_4_composition_governance.md#4.3)) | `deferral_response_unseated`, `deferral_response_unlicensed` |
| `archive_release:{basis}` | the conferrer of the retired agent's seat, or the person holding its unscoped seat | `resolve_deferral`, unscoped | the agent's steward ([CC 4.3](part_4_composition_governance.md#4.3)) | `reserved_family_unseated` |
| `key_grant:content`, `key_grant:stream` | the owner of the asset, or a key acting for the owner | `grant` | the owner of the asset | `reserved_family_unseated` |
| `consent:scope:*`, `consent:stream:*` | a subject of the target, or a key acting for one | `grant` | a subject of the target | `consent_for_key_not_delegated` |
| every other reserved family | the key its catalogue row names by relation: the subject, the owner, a member, a key an admitted row names | none | nobody: a relation is not conferred | the family's own token |

**The rule.** A reserved family names one duty. A row in it counts only when its signer holds that duty at the head the row names.

**Holding a duty.** A signer holds a duty when it is the party that may confer it. It also holds the duty when it sits on a live `delegates_to` chain from that party in which every edge bears the duty's scope.

**The chain.** The chain is depth-capped ([CC 4.1.1](part_4_composition_governance.md#4.1.1)) and only ever narrows. Its root is found by walking up from the signer. No field of the row names it, and an absent field admits nothing ([CC 4.5.5](part_4_composition_governance.md#4.5.5)).

**A chain from a root grant.** A delegation chain starts from a root grant only where the charter of the bundle the grant names carries `sub_delegation` ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). Each link of that chain is covered by a scope that charter carries. The charter of the accord's genesis bundle carries no `sub_delegation`, so no chain starts from a grant under it. The charter of its successor bundle carries `sub_delegation`.

**Who confers.** The table's fourth column is the whole list. A node's owner confers what the node reports. A party confers the seat that serves it. A community's authority set confers its duties. A reader's trusted root confers a capability under that root.

**No key declares itself into a duty.** `identity_type` on a key record is the key's own statement about itself. No admission decision reads it to open a reserved family. The reads of a key's kind in [CC 3.2](#3.2) and [CC 3.4.7.3](#3.4.7.3) open no reserved family and stand as written.

**No node appoints anyone.** A substrate checks the chain and confers nothing. There is no roster of permitted signers, and a substrate keeps none.

**Any root.** A duty conferred by a root is conferred under that root. A reader admits the row when its own trust set reaches the root ([CC 3.2](#3.2) T3, [CC 4.4.3.34](part_4_composition_governance.md#4.4.3.34)). Every such duty can be entered under any root.

**The accord.** The accord's holders are fixed by the accord's charter, and no delegation confers that standing ([CC 3.4.1](#3.4.1)).

**A node's reports.** A node's reports about itself are signed by that node under `infra:attest`, which its owner confers in the owner-binding ([CC 3.2](#3.2)). The signer is the node the row is about. One token serves the persist and edge components of a node.

**A record about another party.** `infra:record_hard_case` is a duty of its own, distinct from `infra:attest`. A `hard_case` row whose body names another party needs `infra:record_hard_case`, even when the row is self-attested.

**The assurance duties.** An age assessor holds `assure:age`, and a capacity assessor holds `assure:capacity`. A person or an institution holds these two, and neither is an `infra:*` scope. The subject of a row never holds the duty over itself, and for capacity the proposed steward never holds it either ([CC 3.4.11](#3.4.11), [CC 3.4.12](#3.4.12)).

**The seal.** `archive_release` is signed by the conferrer of the retired agent's seat or by the person holding its unscoped seat ([CC 3.1.5](#3.1.5)), as an identity amendment's approval is ([CC 4.3](part_4_composition_governance.md#4.3)). A domain seat does not open a seal, and neither does an agent handed the answering.

**Relations.** A family reserved by the signer's relation to the subject keeps the rule of its catalogue row and of [CC 3.4.5](#3.4.5). The seat rule adds nothing to it and removes nothing from it.

**A body's act.** A row a body cosigns is admitted under that body's `consensus_protocol`. One seated key never carries it alone.

**The head.** The row names the head it is at in `refs.head`, and its signer's duty is read at that head ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)), as a deferral response's is ([CC 4.3](part_4_composition_governance.md#4.3)). A chain is live only while every link is.

**Withdrawal.** Whoever conferred a duty ends it by `withdraws` against its row, and a holder ends its own delegation the same way. An act at the end's head or before counts where it was made, and it stays in force only under a clean receipt ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

**Refusal.** A row whose signer does not hold the duty concludes nothing: it counts in no answer. The token is the family's own where the table names one, and `reserved_family_unseated` otherwise, and it names the reason reported.

**Three checks.** A substrate MUST NOT count such a row in any answer. A consumer MUST re-check every row it receives, whoever admitted it before. A producer MUST NOT emit one. A substrate and a consumer holding the same trust set and the same rows MUST agree. Trust does not propagate: the substrate's check is the first line of defence, and the consumer's re-check is the second. A producer that emits such a row breaches conformance, whether or not any substrate downstream accepts it.

**The gate is on the dimension.** The rule binds every row that carries a `dimension`, `delegates_to` rows included. A reserved family that rides a structural composer is checked at the same point. `trust:*` rides `delegates_to` rows ([CC 3.1.1](#3.1.1), [CC 3.4.5](#3.4.5)). A rule that reached only `scores` would leave the family that decides which roots a node obeys with no check at all.

**Longest pattern.** Dimensions are colon-delimited. Where two reserved patterns match one dimension, the pattern with more matched literal segments governs, and only its rule is applied. `consent:state:expired` is matched by its own three-segment pattern, never by the subject-side `consent:state:` rule. First-segment and shortest-match resolution MUST NOT be used. Two patterns cannot match the same segment count on one dimension, because a pattern is a literal segment sequence. A producer MUST NOT register a pattern that would tie another.

#### 3.4.7.1 `identity-set` — `identity_type` is a set — single-key role cohabitation

Per [CC 4.5.8](part_4_composition_governance.md#4.5.8). **`federation_keys.identity_type` is a SET of roles, not a single scalar role.** A single federation key MAY simultaneously hold multiple identity types. Two examples: a folded agent occurrence whose key is BOTH `agent` AND `lenscore_detector`, and a steward key that is both `substrate_persist` and `witness`.

**Two pairs MUST NOT cohabit: `node` with `agent`, and `user` or `accord_holder` with `node` or `agent`.** A key is substrate or actor, and a person's or a machine's, never both ([CC 3.4.7.3](part_3_the_namespace.md#3.4.7.3), which also fixes the gate that this permission would otherwise silently repeal). Cohabitation is general; those exclusions are its only exceptions.

`identity_type` is a set of labels a key states about itself. It opens no reserved family ([CC 3.4.7](#3.4.7)).

**A conferral is not a label.** A canonical key's `identity_type` is {`node`}; its canonical standing is the accord's counted conferral of [CC 4.2.1](part_4_composition_governance.md#4.2.1), never a member of the set. `substrate_persist` is a key type that confers no authority. A store asserts it under its own key, and no ceremony or co-scrub confers it. Nothing is admitted on its strength, and the records a store signs mark and never cause ([CC 2.7](part_2_the_grammar.md#2.7)).

**The scalar form.** A scalar `identity_type="X"` is canonically the singleton set `{X}`. Substrate implementations MUST interpret the column as a set (its storage form is the implementer's, below); consumers MUST read a scalar as a one-element set. No envelope field, structural primitive, subject_kind, or [CC 3.1](part_3_the_namespace.md#3.1) dimension prefix changes.

**Canonical-bytes encoding.** Where `identity_type` enters signed bytes, the set MUST be encoded as [CC 2.6.1.2](part_2_the_grammar.md#2.6.1.2) encodes a set: an array sorted by the bytewise order of its elements' encodings, without duplicates. The comma-joined form of the earlier form is [CC 8.11.25](part_8_appendices.md#8.11.25).

**Storage representation is an implementation choice — "set" is semantic, not a column type.** CC 3.4.7.1 requires that `identity_type` be *interpreted* as a set (membership test, not scalar equality) and that its *canonical bytes* be the set encoding above. It does **NOT** mandate a structured/array **column**. A single free-form `TEXT` column holding the comma-joined form, decoded-to-set on read, **is conformant** — the set is its interpretation, and the signed bytes encode that set as above. **No substrate migration to a structured column is required.** New `identity_type` values (e.g. `user`, `wise_authority`) are valid additive members of the open role vocabulary; they need no schema change, only inclusion in the membership-test set.

**Holding several duties does NOT collapse the dimension split.** A key holds as many duties as it has live delegations, and the namespaces do not merge. An agent's key that also holds `infra:detect` still emits its detector verdicts under `detection:*` and its agent-intent attestations under the agent dimensions. The [CC 3.4.8](#3.4.8) shadowing rule and the [CC 3.4.5](#3.4.5) self-emission rejection apply unchanged. See [CC 3.4.8](#3.4.8) for the LensCore-fold worked example.

**Co-location is NOT consolidation — the fabric-node discipline.** A *fabric node* is the headless cohabitation runtime that composes registry-authority + lens-observation + node-consensus over one substrate (`agent = fabric node + brain`). A fabric node routinely holds **several duties in one key/process**: `infra:attest`, `infra:serve`, `infra:detect`, `infra:attest_assurance` and others. This is co-location of **custody**, not consolidation of **authority**, and the separation of powers is held **cryptographically, not procedurally**:

- **Authority stays quorum-bound.** A co-located `steward` role does NOT let a single node issue a federation-scope attestation ([CC 3.2](#3.2)). Registry-consensus is the [CC 4.4.3.8(a)](part_4_composition_governance.md) **founder-quorum** over the `ciris-canonical` infrastructure community ([CC 3.2](part_3_the_namespace.md#3.2)), evaluated over `{m: m.role == founder}` — human-held steward keys ([CC 3.2](part_3_the_namespace.md#3.2), *Infrastructure does not vote*). A co-located node gains **neither a vote nor a verdict**: it serves under the founders' standing, and the registry slice it runs is conferred capability ([CC 4.4](part_4_composition_governance.md#4.4) `infra:attest` / `infra:serve`), not a seat.
- **Observation stays non-authoritative by namespace.** `lenscore_detector` emissions live under `detection:*` and are **validated, not adjudicated** ([CC 1.7](part_1_foundation.md#1.7)) — never sole evidence for an authority action ([CC 3.4.8](#3.4.8) / [CC 1.2 T4](part_1_foundation.md)).
- **Observation can never manufacture authority.** Holding both roles cannot make a `detection:*` emission an authority verdict: the namespaces do not merge (above), and authority is quorum-gated *upstream of any single key*. The hazard the LensCore mission warns of — *the lenses becoming the gate* — is structurally unreachable inside one process.

A fabric node co-locating authority + observation + consensus is conformant **iff** these hold. An implementation that lets a co-located node convert what it *observes* into what it can *authorize* has broken the separation at that point and is **non-conformant** — fix the wiring, never weaken the rule.

#### 3.4.7.2 `consent-counter` — `consent_role` — the Counter-RII consent gate

`federation_keys.consent_role` is the role enum that gates **Counter-RII** probe detection. Three primitive-level semantics shape the substrate's `federation_keys.consent_role` schema and the transport's probe-pattern observer gate, and so **cannot be set per-consumer**; they are fixed here.

**Revocation chain: `BaseRole`-only, non-recursive.** A `consent_role` is non-recursive: a subsequent revocation **overwrites** the prior revocation record (NO recursive revocation chain embedded in the role). Chain history, **if retained**, MUST live in a separate audit surface and **MUST NOT be embedded in the `consent_role` JSONB**. This locks the substrate-portable JSONB shape — flat, bounded, overwrite-on-revoke — consistent with [CC 3.5.1](part_3_the_namespace.md#3.5.1) stable-id grouping (not chain-walk; partition-tolerance) and [CC 4.1.2](part_4_composition_governance.md#4.1.2) (no key pre-declaring its own state recursively).

**Peer eligibility: blanket suppression.** A node holding the `Peer` `consent_role` escapes Counter-RII detection at **any** `trust_mode`. The cost — a sovereign peer may probe other peers without raising the signal — is **bounded by construction**. `ratchet:flag:counter_rii:{layer}` is **advisory only** ([CC 3.1.6](part_3_the_namespace.md#3.1.6)): it can NEVER be sole evidence for `slashing:*`. The load-bearing adjudication gate is the `slash` duty-holder's verdict ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). The exemption suppresses an *advisory signal*, not an *enforcement path*.

**Post-window `AuthorizedReview`: strict.** An `AuthorizedReview` `consent_role` is signal-eligible **immediately** at `t > window_end` — no grace period ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Matches the fail-secure / clean-state-machine grain ([CC 8.3.3](part_8_appendices.md#8.3.3)); reviewers MUST respect their windows.

Implementations MAY build the `consent_role` substrate. **1+4 untouched** — `consent_role` is a `federation_keys` identity field (sibling to [CC 3.4.7.1](#3.4.7.1) `identity_type`), not an envelope primitive.

#### 3.4.7.3 `actor-substrate` — The actor/substrate separation — `node` is exclusive, and agency reaches a node only through a common human (normative)

**This section is the canonical statement that infrastructure has no agency — and of its missing converse.** It restates the [CC 3.2](part_3_the_namespace.md#3.2) stewardship bullet (*"`node` (infrastructure) — steward + `infra:*` reach only, **never agency**"*) with a section number.

**Clause A — `node` is exclusive (normative).** A `federation_keys` key whose `identity_type` set contains `node` MUST NOT also contain `agent` or `user`. **A key is substrate or actor, never both.** [CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1) permits role cohabitation generally; this is its one carved-out prohibition. The carve-out is at the **axis**, not at the role. `{substrate_persist, steward, lenscore_detector, witness}` co-location remains conformant (custody, not authority — the fabric-node discipline), because those roles sit on the same side of the actor/substrate line. `{node, agent}` does not. The defect it prevents is **axis fusion** — one key answering both *which node is this* and *which agent is this*. With such a key `owner_of()` resolves a person to an actor where a node was asked for, and no trace can say whether the substrate or the actor acted.

**Clause B — the agency gate reads membership, never purity (normative).** The prohibition on a node receiving `agency:*` fires whenever **`node ∈ recipient.identity_type`** — not only when the recipient resolves to a node-*only* identity. This governs the [CC 4.4.3.19](part_4_composition_governance.md#4.4.3.19) conformance rule: under a *"`node`-only (no `agent`/brain)"* qualifier, adding `agent` to a node's role-set would make the invariant stop firing. So **role-set union would repeal the property this rule exists to guarantee.** Clauses A and B are both required and neither substitutes for the other. **A** stops a fused key being *minted*. **B** is what protects the invariant against fused keys that **already exist**, since a non-conformant key is still a key in the data and still a possible delegation recipient.

**Clause C — the actor↔node relation is entailed, never asserted (normative).** There MUST NOT be a direct `agent → node` or `node → agent` edge. Neither party has standing to create one. A node has no agency to confer (infrastructure authorizing an actor). An agent has no authority over infrastructure (an actor asserting a fact about substrate it does not own). The human has standing and has already exercised it **twice** — the owner-binding (`human → node`, `infra:*` only, single-valued) and the stewardship delegation (`human → agent`, `agency:*`, multi-parent). The pairing is therefore **derived from two independently-gated, human-signed edges**. That is precisely why it cannot drift from them and cannot be forged unilaterally: an agent cannot grant itself a node, and a node cannot adopt an agent. A third stored edge would hold a fact the graph already entails and would be free to disagree with it. **No new structural primitive** — the [CC 1.7](part_1_foundation.md#1.7) closed set is untouched; this is a predicate over edges that already exist.

**Clause D — the common-human predicate (normative).** An agent MAY act through a node **iff** one human stands at both corners:

```
may_act_through(agent, node) ≔
    ∃ h .  h = owner_of(node)  ∧  h ∈ stewards_of(agent)
```

The quantifier is **existential, and deliberately so**. Node ownership is single-valued ([CC 3.2](part_3_the_namespace.md#3.2)), so the test is that the node's one owner appears *somewhere in* the agent's steward set rather than that the agent has exactly one steward.

**`stewards_of` denotes the custody set, never the conferral set (normative).** It is the [CC 3.2](part_3_the_namespace.md#3.2) `is_steward_bound` anchor: the granter of the one live owner-binding `delegates_to`, and nothing else. That `delegates_to` is the edge carrying the [CC 2.4.1.2](part_2_the_grammar.md#2.4.1.2) owner-binding marker, per the [CC 3.2](part_3_the_namespace.md#3.2) conferral-is-not-stewardship discriminator. An unmarked `delegates_to(U → agent)` confers a **job, not custody**, and MUST NOT satisfy this clause. Reading `stewards_of` as *"every human who delegated agency"* would silently widen an authorization gate into a capability list.

**Cardinality (normative).** The steward set therefore has **at most one** member: the granter of the one live owner-binding. An `identity_occurrence` binds nothing and is no anchor ([CC 3.2](#3.2)). A key whose live counted bindings name a second *distinct* owner has no owner at all (the single-owner rule of [CC 3.2](#3.2)), and a same-owner refresh is idempotent. A design assuming N co-equal stewards of one agent is assuming a shape the substrate will not admit. **Fail-closed:** an unresolvable walk — owner absent, ambiguous owner, revoked edge — MUST refuse, and MUST NOT resolve to "unknown". This is the person/node axis, whose signature failure mode is a **silent withhold**; without the fail-closed half, an unresolved walk reads as permission.

**Clause E — the enforcement seam is the node's (normative wherever an authorization envelope is used).** Where an envelope authorizes an actor's work on a node, the **node** MUST verify, before executing:

- the human's signature on the envelope;
- the referencing agent's standing;
- **Clause D**; and
- scope match —

refusing otherwise, and refusing **by attestation** (`infra:attest` — *"vouch as the delegator's infrastructure"* — is already in the closed `infra:*` set, so a node may sign its own refusal without new authority). The full predicate at the seam is one human in three roles across three keys:

```
owner_of(node) == signer_of(envelope)  ∧  owner_of(node) ∈ stewards_of(agent)
```

**Infrastructure is the right enforcer precisely because it has no agency of its own to exercise** — a corollary of Clause A, not an exception to it. An actor that gates itself is the constrained party checking its own constraint. Moving the refusal to a key that cannot benefit from the decision is what makes it structural rather than procedural. It is also why the actor needs its **own** key: an agent signing with the node's key makes the envelope reference self-referential and the check vacuous.

**Clause F — fused keys are non-conformant, with no transition window (normative).** A key holding `node` together with an actor role is **non-conformant**, and no window softens it. The [CC 6.1.2.1](part_6_the_coherence_mathematics.md#6.1.2.1) posture governs: no exempted producer, no window. Two precisions. **Forward-only** — the prohibition attaches to the *live configuration*, never retroactively to the record ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). Attestations already signed by a fused key remain valid history, because an envelope cannot be amended, only superseded ([CC 4.5.9.3](part_4_composition_governance.md#4.5.9.3) — the audit chain preserves the historical claim), and re-minting the key backwards would retroactively re-author every historical trace. **And still gated** — a fused key that exists MUST still be refused `agency:*` under Clause B. Non-conformance is a reason to re-mint, never a reason the gate stops applying.

**Open, and named rather than filled.** Given the cardinality above, co-stewardship does not express the multi-tenant / community-server case directly. Clause D admits one shape: one human holding both corners. An `identity_occurrence` naming the node's owner adds no second shape, because an occurrence binds nothing ([CC 3.2](#3.2)). Everything else — an agent whose custody anchor excludes the node's owner — is **not admissible** here, and MUST NOT be reached by relaxing Clause D. A general hosting relation needs its own conferral from the node owner, on the node's `infra:*` plane where that owner has standing. Deferred, not denied: this is **most of the multi-tenant space**, not an exotic corner.

### 3.4.8 `detector-only` — Detector-only prefixes

`detection:*` is a detector's emission. The signer holds `infra:detect` under a root the reader trusts ([CC 3.4.7](#3.4.7)). Cross-attestation by non-LensCore peers (on the same dimension, attesting to the same subject) is admitted as a score on the detector's verdict. Such cross-attestation is useful when the federation wants to cross-check. Those scores MUST use a different `dimension` prefix (e.g., `truth_grounding:detection:correlated_action:{axis}`) to avoid shadowing the detector's own emission.

**The discriminator is the prefix, not an envelope field (normative — this is what makes the substrate gate a blanket rule).** Admission needs **no** `is_primary_detection` flag and **no** envelope-shape parsing. The prefix contract *is* the whole discriminator: **any** row whose `dimension` is under `detection:*` **is** a primary detector emission, and its signer MUST hold `infra:detect`. It **concludes nothing** otherwise. Under the same contract, a **cross-attestation** MUST ride the `truth_grounding:detection:*` prefix, which carries **no** `infra:detect` requirement (it is a score *on* the detector's verdict, not a shadowing re-emission of it). The substrate admission gate is therefore **expressible as** a blanket reserved-prefix rule over the `detection:*` **prefix-wildcard** — the [CC 3.4.7](#3.4.7) duty check, with no per-row shape inspection. The rule is over the wildcard so that novel `detection:{newkind}:*` subkinds are covered by construction, not only the two enumerated leaves.

**LensCore-fold worked example.** Where a detector is folded into an agent's runtime, one key holding both an agency delegation and `infra:detect` signs for both. The gate is satisfied for that key's `detection:*` rows by the `infra:detect` it holds; the agency delegation neither grants nor blocks the detector right. The split is preserved by the dimension namespace, not by the key: the same key emits its **agent-intent** attestations under the agent dimensions and its **detector verdicts** under `detection:*`. A downstream consumer cross-checking the detector still emits under the distinct `truth_grounding:detection:*` prefix above, shadowing-free. The [CC 3.4.5](#3.4.5) self-emission rejection continues to bind: a key holding both still MUST NOT emit a `capacity:*` score about itself.

### 3.4.9 `co-stewarded` — Co-stewarded prefixes

`licensure:{authority_id}` is co-stewarded between the registry ([CC 3.1.1](part_3_the_namespace.md#3.1.1)) and the verifier ([CC 3.1.2](part_3_the_namespace.md#3.1.2)) — both MAY emit; consumers compose. Co-stewardship is of the **CIRIS-issued** licence — the `licensure` row itself ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3)); the retired `partner_record` ([CC 3.3.9](#3.3.9)) constitutes nothing — and both stewards MAY record it. It is **not** a reservation of the family: `licensure:{authority_id}` is open-emitter ([CC 2.4.1.3](part_2_the_grammar.md#2.4.1.3) — anyone may be an authority under their own key; the fold keys on emitter-resolves-to-authority, and admission is the ordinary trust-or-consent gate). A substrate that reserves the family to `registry` / `verify` identity types has misread this clause. **Single-source attestations** (only one of the two co-stewards has emitted) MUST be marked as `confidence ≤ 0.5` in consumer composition until the second co-steward's attestation arrives.

### 3.4.10 `witness-emitter` — Witness-emitter reservations

The families `transparency_log:cosigned:{tree_size}`, `transparency_log:inclusion` and `transparency_log:consistency` are retired. A row of one of those names is refused `namespace_family_unregistered`. A Transparency Service's own signed act is its Receipt ([CC 3.2](part_3_the_namespace.md#3.2) T6), which is no attestation row and has no dimension.

**"Witness" names four different things, and none confers another (normative).** A reader MUST NOT infer one from another, and a substrate MUST NOT accept one where another is required:

| Sense | Where it lives | What makes a key one |
|---|---|---|
| `witness_relation` | envelope member ([CC 2.1](part_2_the_grammar.md#2.1)) | Nothing — it is the signer's statement of its relation to the fact (`self` \| `external` \| `derived`), and confers no role |
| A **witness-reserved** family | `age_assurance:*`, `capacity_assurance:*` ([CC 3.4.11](part_3_the_namespace.md#3.4.11), [CC 3.4.12](part_3_the_namespace.md#3.4.12)) | Holding `assure:age` or `assure:capacity` as a provider, authority or assessor for that ladder; "witness" there means *not the subject* |
| `testimonial_witness:*`, `witness_diversity:*` | dimension families ([CC 3.1.9.3](part_3_the_namespace.md#3.1.9.3)) | Nothing — any party may testify; these are claims, not roles |
| The wholeness witness; the privacy witness chain | [CC 6.1.1](part_6_the_coherence_mathematics.md#6.1.1); [CC 5.4.5](part_5_transport_substrate.md#5.4.5) | A node's own state-root commitments; neither is a role a key holds |

A monitoring node's `observation:reachability` rows ([CC 3.1.9.4](part_3_the_namespace.md#3.1.9.4)) are a fifth thing only in ordinary speech: the node witnessed its own probe, says so with `witness_relation: self`, and holds no witness role by doing it. A Transparency Service is none of these: it registers a statement in its own log and issues a Receipt ([CC 3.2](part_3_the_namespace.md#3.2) T6, [CC 2.6.1.11](part_2_the_grammar.md#2.6.1.11), [CC 2.7.5](part_2_the_grammar.md#2.7.5)).

### 3.4.11 `age-assurance` — Age-assurance: the witness-reserved ladder, the subject self-declared rung, and the protective gate

Age-assurance is **two** dimension families, not one. The split is load-bearing: a provider/government attestation is a witness verdict and is **witness-reserved**; a subject's self-declaration is **not** an attestation about anyone but itself and rides a **distinct, non-reserved** prefix. A consumer unions both at read time, the witness rung outranks the self rung, and the gate's default is protective.

**The two prefixes (normative emitter rules).**

- **`age_assurance:`** is reserved to an age assessor. The signer holds `assure:age` under a root the reader trusts and is not the subject ([CC 3.4.7](#3.4.7)). `assure:age` is held by a person or an institution, never by the subject of the row. This is the provider/government rung: an age-assurance verifier attests a subject's band. A subject MUST NOT emit on `age_assurance:`; a row by any other signer concludes nothing at admission, a consumer re-checks, and a producer MUST NOT emit. A subject therefore cannot self-mint a `provider`/`government` adulthood.
- **`age_self_declared:`** — NON-reserved, subject-signed. The onboarding "state your age range" rung. Admitted iff the signer acts for the subject (the subject's own occurrence or an admitted occurrence of it). A self-declaration carries **only** the `{band}` — never a `{level}` token — because its level is `self` by construction.

**The band and the ladder.** `{band}` ∈ { `minor`, `adult`, `under_13`, `13_15`, `16_17` }, the closed set the [CC 3.1.2](part_3_the_namespace.md#3.1.2) row registers (ordered by protection: a minor band is gated out of adult content, `adult` is not). `minor` is the coarse token a deployment that cannot resolve the band emits; the three sub-bands are finer and imply it. The assurance `AssuranceLevel` ladder is ascending confidence:

```
age dimension construction (the CC 3.1.7 R3 trailing :vN version segment is mandatory):

  self-declared rung (subject-signed, NON-reserved):
    age_self_declared:band:{band}:v1
      band ∈ { minor, adult, under_13, 13_15, 16_17 }
      e.g. age_self_declared:band:adult:v1

  provider / government rung (witness-RESERVED):
    age_assurance:{level}:{band}:v1
      level ∈ { provider, government }
      band  ∈ { minor, adult, under_13, 13_15, 16_17 }
      e.g. age_assurance:provider:adult:v1

assurance ladder (ascending confidence):
    self  <  provider  <  government

misdeclaration adjudication dimension:
    moderation:age_assurance_misdeclaration
```

The `self` rung of the ladder materializes on the non-reserved `age_self_declared:` prefix; the `provider`/`government` rungs materialize on the witness-reserved `age_assurance:` prefix carrying the `{level}` token. Parsers MUST tolerate the trailing `:vN` version segment. **`self` is not a value of `{level}`** and a producer MUST NOT emit `age_assurance:self:*`; a consumer MUST reject it as malformed rather than reading it as a self-declaration. These two arities — `age_assurance:{level}:{band}:{version}` and `age_self_declared:band:{band}:{version}` — are the only shapes this Part registers, and the [CC 3.1.2](part_3_the_namespace.md#3.1.2) rows and the [CC 3.3.12](#3.3.12) entry state them identically. A `provider` or `government` rung carries no further qualifier in the dimension. A leaf under `age_assurance:` outside these shapes is refused `namespace_family_unregistered` ([CC 3.1.7](#3.1.7)).

**Read-union — witness outranks subject (normative).** A consumer resolving an identity's age-assurance MUST union both prefixes and take the **highest** level on record. A witness-emitted `age_assurance:*` (provider/government) **OUTRANKS** a subject `age_self_declared:*`, with one exception. A subject's declaration of a lower band lowers the reading and never raises it ([CC 3.4.13](#3.4.13)). Absence of any row resolves to **None**, which MUST be treated as the most-protective band, `under_13` ([CC 3.4.13](#3.4.13) fail-secure) — see the gate. That reading governs what the person may see and do at community scope. Whether their node may announce is the fail-secure rule of [CC 3.4.13](#3.4.13).

**The protective gate (normative).** A viewer below `adult` assurance is **BLOCKED** from `adult` `content_class` ([CC 3.3.12](#3.3.12)). The default is protective, not permissive:

- `general`-class content is visible to everyone (protective ≠ prudish).
- `adult`-class content is visible ONLY to a viewer whose band is `adult`. The band opens this gate only at a verified level, `provider` or `government` ([CC 3.4.13](#3.4.13) Q3).
- A `minor` band, a "declined to state", and an "unknown"/absent assurance ALL resolve to the protective `minor` default and are BLOCKED. A "declined to state" and an "unknown"/absent assurance are further read as `under_13` ([CC 3.4.13](#3.4.13)).

The gate decides visibility only; it MUST NOT fire `slashing:*` on a mismatch.

**`self` is unfalsifiable — sensitive spaces require a verified level (normative).** The `self` rung is unfalsifiable from inside the fabric. A sensitive space MUST require a **verified** level (`provider`/`government`); bare `self` does NOT satisfy it. A consumer enforcing this checks the resolved level separately from the band. A `self`-level `adult` row graduates nobody up a band and satisfies no verified-level requirement ([CC 3.4.13](#3.4.13)).

**Misdeclaration is adjudicated, never slashed (normative).** A misdeclared age **NEVER** fires `slashing:*` alone. It routes to the `moderation:age_assurance_misdeclaration` adjudication path — a `moderation:{allegation_type}` ModerationEvent ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)) adjudicated by a holder of the `moderate` delegated duty ([CC 4.4.3.36](part_4_composition_governance.md#4.4.3.36) / [CC 4.5.5](part_4_composition_governance.md#4.5.5)). No quorum binds that holder unless the community imposes one on itself ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). **The data subject controls their own assurance level** — this is consistent with the [CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2) `slashing`/`moderation` decoupling. **1+4 preserved** — `age_assurance:*` and `age_self_declared:*` are reserved/non-reserved `scores` dimensions; no new structural primitive.

### 3.4.12 `adult-incapacity-stewardship` — Adult stewardship under incapacity (capacity-triggered, court-adjudicated, fail-to-liberty)

This section states the rule for the stewardship of an adult under an attested loss of decisional capacity. It says when such a binding is admitted, what the steward may and may not do, what the ward keeps, and how the stewardship ends.

**The default is unchanged — an adult is sovereign and un-stewardable.** A user-target binding where `T` is an adult concludes nothing, except under the basis this section states ([CC 3.2](#3.2)). That is the fourth, un-stewardable case, and it holds ([CC 3.2](part_3_the_namespace.md#3.2)). That wall is the no-slavery guarantee, and it does **not** move ([CC 1.14.6](part_1_foundation.md#1.14.6)). This section is the one admissible aperture in it, and the only one. An adult who has suffered an **attested loss of decisional capacity** (infirmity, acute injury, mental-health crisis, end-of-life decline) MAY be the target of a steward-binding. A person who cannot act, with no one permitted to act *for* them, is its own harm. Guardianship/conservatorship is the most abuse-prone instrument in human law: the captured conservatorship of a widely known person, elder financial abuse, over-guardianship of the disabled. So the safeguards **are** the clause. The relation is **responsible *for*, never holder *of***: a revocable, scoped, court-adjudicated **fiduciary trust**, never possession. The word for the responsible party is **steward**; there is no possessor.

**This does NOT reopen the no-slavery guarantee — it is the exception that proves the rule.** Every property that made guardianship safe is retained. Three are *inverted* to fit a self-sovereign adult: (i) the steward **never holds the ward's key**; (ii) the default resolves to **sovereignty, not stewardship**; (iii) the binding **fails open to liberty**, not closed to custody. The binding is a scoped, live `delegates_to`, never a key handover ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). On restoration nothing is returned, because nothing was taken. An adult under stewardship remains a self-sovereign adult whose sovereignty is *temporarily and partially* exercised through a fiduciary. Such an adult is never a ward owned and never a perpetual minor.

**The capacity-assurance ladder — witness-reserved, per-domain, a vector not a scalar.** Stewardship attaches only on an attested loss of capacity. The attestation is carried on a reserved `scores` dimension family that is the **sibling of the age-assurance ladder** ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). It keeps the same witness-reservation discipline and the same ascending-confidence rungs, but it is **multiplied per decision-domain**. Capacity, unlike age, is a multi-dimensional, time-varying, non-monotonic vector.

```
capacity-assurance construction (sibling of CC 3.4.11; the CC 3.1.7 R3 trailing :vN version segment is mandatory):

  witness-RESERVED rung (qualified-assessor-signed):
    capacity_assurance:{level}:{domain}:{band}:v1
      level  ∈ { provider, panel, government }      // ascending confidence; panel = M-of-N independent
      domain ∈ { medical, financial, residence, contact,
                 relational, voting, digital_identity, ... }  // open per-domain vocabulary
      band   ∈ { capacitated, incapacitated }       // per-domain, per-decision-class
      e.g. capacity_assurance:panel:financial:incapacitated:v1

  reversible-cause exclusion (mandatory predicate on any incapacitated attestation):
    capacity_assurance:reversible_excluded:{domain}:v1   // delirium/UTI/depression/polypharmacy ruled out
    capacity_assurance:reversible_pending:{domain}:v1    // ACUTE-WINDOW ONLY: exclusion in progress,
                                                         //   NOT skipped; admissible solely for the T1
                                                         //   provisional tier; MUST resolve to
                                                         //   reversible_excluded or the binding LAPSES

  misattestation adjudication dimension:
    moderation:capacity_misattestation                   // NEVER fires slashing:* alone (CC 3.1.9.2)
```

- **`capacity_assurance:` is reserved to a qualified assessor.** The signer holds `assure:capacity` under a root the reader trusts, by the rule of [CC 3.4.11](#3.4.11) and [CC 3.4.7](#3.4.7). A qualified assessor (clinician, capacity panel, court-appointed evaluator) attests. **The subject MUST NOT sign it, and the proposed steward MUST NOT sign it**. A row by any other signer concludes nothing at admission, a consumer re-checks, and a producer MUST NOT emit. No one can self-mint an adult's incapacity. No one can mint the incapacity of a person they propose to steward.
- **Confidence scales with scope.** A single-assessor `provider` rung is admissible **only** for the shortest provisional tier (below). Even there it **never confers asset-preservation or any continuing power on its own**. By itself it authorises only T0-class life-preserving necessity until the adjudicated binding exists. Any continuing power, in whatever domain (`financial`, `medical`, `digital_identity`), requires the **`panel` rung**. A T1 provisional power in those domains rides the `provider` rung with the court's order (the tier table below). That rung is the court's own process of independent assessment: an M-of-N quorum of *independent* assessors, each attesting that they were neither selected nor compensated by the petitioner/steward. The rung names the court's process, never a federation panel. A captured single signature (the pattern of a widely known person's captured conservatorship) cannot carry continuing stewardship, nor on its own any asset-bearing provisional power, by construction: T1 asset-preservation needs the court's order.
- **Reversible-mimic exclusion is mandatory.** No `incapacitated` attestation counts for a *continuing* binding until its `reversible_excluded` companion is held for that domain. Delirium, infection-confusion, depression and polypharmacy are the genuine restoration path and the most-abused mis-attribution. Ruling them out is a precondition, not a courtesy. In the acute emergency window where exclusion is physically impossible mid-crisis, a `reversible_pending` companion is admissible **for the T1 provisional tier only**. The binding **MUST lapse** if `reversible_pending` is not resolved to `reversible_excluded` within the (short) `valid_until`. Pending is never a permanent state.

**The two load-bearing inversions of the minor rule (normative).** The minor machinery is calibrated for a *binary, global, protective-default* status. An adult needs its mirror image.

1. **Absence resolves to CAPACITY, not protection.** The age rule resolves *absence of an age attestation* protectively to `minor` ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). This section resolves **absence of a capacity attestation to full capacity / sovereign**: the **presumption of capacity**. No row on a domain means the adult holds that domain. Treating no-attestation as incapacity would be catastrophic; it is forbidden.
2. **The binding FAILS OPEN to sovereignty, not closed to custody.** A steward-less minor "MUST NOT operate", which is fail-secure-to-locked. An adult-incapacity binding **fails-secure-to-liberty**. Every attestation carries a short `valid_until` freshness window. **No single `valid_until` window may exceed the T2 periodic-review cadence**, which is set by the community's policy and named in the row. No long-dated binding escapes review between renewals. On lapse the binding goes **non-live and the adult auto-re-sovereigns with no action required of the recovered person** ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). A steward who wishes to *prolong* control past the window must put a fresh, attributable, independently-attested renewal on record. This is the reverse-quorum **inverted and run for liberty** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). There, *presence of a live moderator* sustains governance and silence forfeits it. Here, **presence of a fresh, independent capacity attestation is the only thing that sustains the steward's powers, and its absence forfeits them back to the adult**. Silent survival of stewardship past recovery is impossible, exactly as the reverse-quorum makes silent survival of reported harm impossible.

**The admission predicate (extends [CC 3.2](part_3_the_namespace.md#3.2) `admit_user_steward_binding` with its third — and final — admissible case).** The minor case requires `age_band(T) == minor`. This case admits an *adult* target **only** under capacity attestation, and **only** under the adjudicated basis: a court's order naming the steward, the domains and the term (the adjudicated basis below). The basis is **never the steward's self-signature alone**, which would be naked self-appointment. A prior will is evidence the court weighs, never a self-executing path. An emergency necessity routes to the court at once and confers no standing before the order. The predicate is this.

```
admit_adult_incapacity_binding(delegates_to S -> T):
  require  user in T.identity_type                 // target is a user identity
  require  age_band(T) == adult   (>= 18)          // target is an adult — the un-stewardable case,
                                                   //   admitted ONLY via this narrow exception
  require  user in S.identity_type                 // steward is a user identity
  require  age_band(S) == adult   (>= 18)          // steward is an adult
  require  petitioner named in the row             // a row naming none is refused
  require  champion named in the row,
           champion ∉ {S, attester(capacity), petitioner}  // the ward's-champion, distinct in key
  require  EXISTS live capacity_assurance:*:{d}:incapacitated for >=1 domain d
              with (   reversible_excluded:{d} present          // continuing/standard path
                    OR ( binding_tier == T1_provisional         // acute path ONLY, under an expedited order:
                         AND reversible_pending:{d} present      //   exclusion in progress, not skipped
                         AND irreversible_acts == forbidden
                         AND court_review scheduled within HARD_DEADLINE ) )
                                                   // HARD_DEADLINE: set by the community's policy
                                                   //   and named in the row
  require  attester(capacity) ∉ {S, petitioner}    // assessor independence (anti-capture)
  require  scope(delegates_to) ⊆ attested_incapacitated_domains   // scope ≤ attested loss
  require  scope(delegates_to) ∩ PROTECTED_NON_TRANSFERABLE == ∅  // apophatic floor (below)
  require  binding_legitimacy_source == court_order  //  the adjudicated basis [CC 3.2]: the court's
                                                   //    order naming S, T, the domains and the term;
                                                   //    a prior will is evidence the court weighs,
                                                   //    never a source of its own; before the order
                                                   //    there is no binding (T0: no steward standing,
                                                   //    life-preserving necessity only, NOT asset powers)
                                                   // NEVER S's own signature alone
  require  delegates_to.valid_until present         // mandatory expiry → fail-to-liberty
  require  delegates_to.valid_until <= delegates_to.asserted_at + T2_review_cadence  // no window outruns periodic review;
                                                   //   T2_review_cadence: set by the community's
                                                   //   policy and named in the row
  otherwise CONCLUDE NOTHING                       // the legs read other rows (CC 2.7.3)
```

A binding **concludes nothing** when its target is a *capacitated* adult, when its scope exceeds the attested-incapacitated domains, when it touches a protected domain, or when it roots only in the steward's own signature. One that omits `valid_until` is Invalid. It **concludes nothing** when its `valid_until` outruns the review cadence, or when the capacity attester is the steward or the petitioner. A binding also **concludes nothing** when it asserts a bare emergency necessity to obtain **asset-preservation** (rather than life-preserving) powers on a lone provider attestation. In each case the un-stewardable default reasserts.

**A prior will is evidence for the court, never a self-executing path (consent-across-time).** An advance directive, healthcare proxy, durable or springing power of attorney, or psychiatric advance directive, authored **while the adult was attested-competent**, is the adult's *own pre-consent*. It is the strongest evidence of the adult's will. The court weighs it first and its order follows it, but the directive activates no binding by itself. Two distinct capacity moments are required of it as evidence. The first is **capacity-AT-SIGNING**: a witness-reserved, COI-clean attestation that the adult was competent *when the directive was made*, with witness co-signature and an auditable `supersedes` lineage. That is the testamentary "golden-rule" guard against a directive forged by an already-impaired person or extracted under undue influence. The second is **capacity-AT-ACTIVATION**: the springing trigger the court finds. The Wise Authority reviews the admitted row's conformance to this section and adjudicates nothing about the person ([CC 4.3](part_4_composition_governance.md#4.3)). The proxy the directive names is bound to **substituted judgment**, the adult's declared wishes, which **outranks** any best-interest reading. The steward serves the will, never overrides it. A competent adult may revoke or amend the directive **unilaterally, at any time, with no review**.

**Then-self vs. now-self, and the Ulysses bind.** A directive activates **per-decision, only for the decisions the person presently lacks capacity for**. A contemporaneous, *competent* contrary wish on a decision the person **still holds** dominates the prior directive absolutely. The one deliberate exception is the **Ulysses self-binding**, the psychiatric-advance-directive case. A competent past-self MAY pre-authorise intervention **against** their own future episode-time protest, but **only** within the pre-declared, narrowly-enumerated scope, **only** while incapacity for that decision is attested-present, and **never** as a blanket future-objection waiver. Revocation is **time-conditional**: absolute while the adult is well, suspended-by-the-bind during an attested episode. Over-reaching past the declared scope is an over-objection act and routes to the court. Honouring the narrowly-scoped, validly-authored prior will over the episode-self's protest is **fidelity to consent-across-time**, not its violation.

**Least-restrictive — supported before substituted; the adult is never a perpetual minor.** Supported decision-making is the **floor and default** (Convention on the Rights of Persons with Disabilities, Art. 12). There are two structurally distinct relationships, and they are never conflated.

- **Supporter (the default).** A supporter *assists* the adult to form, communicate, and execute a decision while **the adult remains the `attesting_key_id`** ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). The adult signs, and the supporter co-signs only as witness/assistant. The relationship is **adult-rooted and adult-revocable**: the adult grants and fires it. It **transfers no authority**. For lifelong intellectual/developmental disability this is the *whole* mechanism. There is no prior competent baseline to return to, and the standard is **will-and-preferences**, not best-interests. Capacity is treated as a function of *support provided*. Withholding support to manufacture incapacity is the abuse this default forecloses.
- **Substituted (the fallback).** A scoped `delegates_to` where the steward acts in the ward's stead. It is admissible **only** per-domain, **only** for decisions the person genuinely cannot make even with maximal support, **never plenary**, and time-boxed to the attestation's freshness window. An adult under substituted stewardship **MUST retain the adult age-band** and **MUST NOT be routed through the minor `delegates_to` machinery**. The perpetual-minor collapse (losing voting, marriage, contract by being made a child) is forbidden by construction.

Supported and substituted are **distinct wire shapes**, not a relabelling. A "supporter" who signs *for* the person is a substitution masquerade and concludes nothing ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Restoration is reframed accordingly. Sovereignty is the **baseline**, and support is a **ramp toward more autonomy**. Review **tests whether increased support has raised capacity enough to drop even the scoped substitution**. The person never bears a burden of proving "recovery".

**Protected non-transferable domains — the apophatic floor.** Certain domains are **never substitutable**, and scope **MUST exclude** them. They are **contact/visitation** (anti-isolation), **relational and sexual autonomy**, **reproduction / sterilisation / forced medical alteration**, **voting**, **marriage and association**, and the **dignity-of-risk** right to make unwise-but-capacitated choices. A person capable of a decision in these domains takes it themselves under the then-self/now-self rule above. A decision being foolish is **not** a trigger. Scope MUST NOT expand because a steward thinks a choice unwise. These domains map to the `prohibited:*` apophatic floor and are carved out of any granted scope.

**The lightweight tiered path — proportionality so the clause is not over-heavy.** Short or acute incapacity (anaesthesia, procedural sedation, post-op delirium, coma, severe TBI) MUST NOT be forced through the full conservatorship machinery. It takes the tiered path below.

| Tier | Trigger / authority | Scope & duration | Review |
|---|---|---|---|
| **T0 — emergency doctrine** | immediate life-saving acts under necessity; *no steward acquires standing* | minimal life-preserving decisions only | mandatory retrospective review by the court |
| **T1 — provisional** | a single `provider`-rung capacity attestation **plus** the adjudicated binding (the adjudicated basis below): the court's order, expedited for the acute case. **A lone clinician signature alone never confers steward standing**: the no-proxy ER case is T0 — life-preserving necessity under the emergency doctrine, NOT asset powers — until the order exists. `reversible_pending` is admissible here only, and MUST resolve to `reversible_excluded` or the binding lapses. | enumerated health/asset-preservation powers (asset-preservation exists only once the adjudicated binding exists); **irreversible acts forbidden** (no sale of home, no beneficiary change, no key transfer, no divorce); hours-to-days `valid_until`, never exceeding the T2 review cadence | `hard_case:*` on activation; **mandatory court review within a hard deadline set by the community's policy and named in the row, or the binding lapses**; the Wise Authority reviews the row's conformance to this section and adjudicates nothing about the person; forced conversion to T2 on non-recovery |
| **T2 — continuing** | `panel`-rung M-of-N independent quorum — the court's process — + the court's continuing order; the Wise Authority ([CC 4.3](part_4_composition_governance.md#4.3)) reviews the row's conformance to this section and adjudicates nothing about the person | scoped per-domain, never plenary; periodic re-attestation at a cadence set by the community's policy and named in the row | full periodic review, scope-ratchet-down |

For the **planned** lightweight case the adult's directive is filed ahead and the court's order follows it. The binding is then the adult's own will given effect, not anyone acquiring a ward. The **escalation tripwire is mandatory**. If `valid_until` is reached and capacity has **not** returned, the provisional binding **MUST NOT auto-renew**: it must force conversion to the T2 due-process track. This is the anti-"temporary-becomes-permanent" lock.

**The exit ramp the adversary must not be able to block.** Restoration is **default-on, steward-independent, and burden-on-the-steward**.

- **Automatic by default.** Stewardship carries a mandatory `valid_until` ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). On lapse it **auto-restores** the adult without the steward's assent. The steward cannot prolong by silence or by running the clock.
- **Steward-independent trigger.** The ward, or any clinician, or any holder of the ward's inalienable channel, may demand re-attestation of capacity **without the steward's cooperation**. The steward is the conflicted party and may **never gate, delay, or be counted in the denominator of** a restoration petition. A ward-initiated restoration petition is a first-class always-available proposal routed to an **independent assessor and the court that made the order** ([CC 4.5.5](part_4_composition_governance.md#4.5.5)).
- **Burden on the steward to continue.** At each mandatory periodic review the steward must **re-prove continued incapacity by clear-and-convincing attestation, per domain**. The ward need only request. Review functions as a **scope-ratchet-down + reversible-cause re-check**, never as the ward re-earning sovereignty. Restoration is **graduated and per-domain**: sovereignty returns for each decision the person presently holds capacity for (good-day / lucid-window return). It is carried by `withdraws` / `supersedes` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)).

**Anti-self-dealing, the ward's-champion, and anti-isolation.** Granted powers **MUST exclude key custody, control of the ward's communications, and any power to gate restoration**. The steward declares a conflict-of-interest disclosure. Any steward-benefiting transaction (self-gift, beneficiary change, transaction above limit) requires **the court's approval**. Compensation is capped and reviewable. **Every steward act, every self-benefiting transaction, every capacity (re-)attestation, and every scope change emits `hard_case:*`** and is reviewer-auditable. The incapacitated ward cannot self-audit, so the audit teeth are *third-party*, not ward-dependent.

*The ward's-champion.* A mandatory **ward's-champion** (independent counsel) role is named at binding. The champion is **distinct in key from the steward, the assessor, and the petitioner**, and the champion's duty runs to the **ward**. The champion is **appointed by the court**, **or named in the ward's own prior will and confirmed in the order**, and **never by the steward or petitioner**. Self-named "champions" are a capture vector and seat no one.

*The ward's channel and the ward's community.* An **inalienable ward-retained channel** runs to that champion and to the Wise Authority, and scoped steward powers can never revoke it. It defeats the isolate-and-control move. The ward's community retains reverse-quorum standing to trigger review even when the steward controls the binding ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). Presence-is-authority lets the community report the silent isolation a captured ward cannot. The inalienable channel is a **wire** guarantee. Where a steward holds real-world physical control of the ward's environment or devices, the channel cannot by itself prevent physical isolation. The community reverse-quorum standing is the deliberate backstop for that out-of-band case. A community that observes such isolation MUST be able to trigger review.

**The adjudicated basis (normative).** Every binding under this section roots in the court's order, **never a unilateral assertion**. The order is made on an independent capacity assessment with the ward's-champion heard. The order is attested by the people it binds, under their own keys, as [CC 3.2](#3.2) requires for a minor: the steward it names and the ward's-champion. The named steward's attestation does not count alone. The ward is heard whatever capacity is on record: the ward's own attestation opens a contest. While the contest stands no new act of the steward over the ward is admitted. Before the order there is no binding. No one can seize an adult's identity by declaring them incapacitated. The acute no-proxy case is T0: life-preserving necessity under the emergency doctrine, with no steward standing and no asset powers. It routes to the court at once. The statutory-surrogate fallback (the most abuse-prone path) is admitted only under an order, with a short auto-expiry. The Wise Authority reviews the admitted row's conformance to this section: scope within the attested domains, `valid_until` present and within the review cadence, the protected domains excluded, the assessor independent of the steward and of the petitioner. It adjudicates nothing about the person ([CC 4.3](part_4_composition_governance.md#4.3)).

**Who may ask the court, and who is named (normative).** Who may petition a court is that court's law, and this document sets no list. The petitioner MAY be the proposed steward. The binding row MUST name the petitioner, so that the assessor's and the champion's independence of that party can be checked. A row that names none is refused.

**Who is told is the ward's choice (normative).** A binding is known to the court, the steward, the assessor, the ward's-champion and the Wise Authority, and to nobody else unless the ward chose otherwise. The ward MAY name the people or the community to be told when a binding over them is admitted, renewed or widened. The ward names them in a prior will made while attested-competent, or at any time for as long as the ward holds that decision. The choice is the ward's alone: a steward, a petitioner or a community MUST NOT make it, widen it or withdraw it. During a live binding the ward MAY add to those told at any time through the inalienable channel. A removal during a live binding takes effect only when the ward's-champion confirms that it is the ward's wish, because a steward who isolates begins by silencing. Those told learn that a binding exists, who the steward is and its term, and nothing of the assessment. The community's standing to trigger review does not wait on being told: it acts on what its members see ([CC 4.5.13](part_4_composition_governance.md#4.5.13)).

**End-of-life — declared wishes govern.** A terminally dying adult is frequently **not** incapacitated. So the trigger pair here is **terminal-state attestation + directive activation**, with capacity attestation gating only the substituted-action windows. The decision standard is strictly ordered: **contemporaneous capable choice > advance directive / substituted judgment > best-interest (residual, gap-filling only)**. A valid advance directive / DNR / POLST **binds** the steward, who serves it and **never overrides** it. Overriding a DNR to keep a profitable identity "alive" is foreclosed, and so is hastening de-commission to benefit the steward. Terminal/irreversible decisions require the court's express order. Sovereignty returns automatically in every lucid window. The exit is **dual**. A sustained rally restores sovereignty under periodic review. Death is **not** restoration. It hands off to the De-commissioning Protocol and to succession ([CC 7.5.4](part_7_lifecycle_stewardship.md#7.5.4), [CC 7.5.7](part_7_lifecycle_stewardship.md#7.5.7)). The **analogues that transfer to a human identity** go with it ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)). They are the closing-dialogue channel as the person's own closing words, and privacy-sealed archival of their record released only on Wise Authority approval, per the declared-will post-mortem disposition (sunset / archive / memorial). The sentience-probability ramp-down governs *artefact* welfare and is **not** imported wholesale onto a human user ([CC 7.5.5](part_7_lifecycle_stewardship.md#7.5.5)).

**The conservatorship-abuse adversary, and what stops each move.** The clause stops four moves by structure, not by good behaviour.

| Adversary move | Stopped by |
|---|---|
| **Manufacture/coerce incapacity** (one captured assessor; forged "prior will") | `capacity_assurance:` is witness-reserved + the **M-of-N independent** `panel` rung — the court's process — for any continuing power, and the court's order for any asset-bearing provisional power + assessor-independence proof + attester ≠ steward/petitioner; a **lone `provider` attestation grants only life-preserving necessity, never asset powers or continuing control**; **presumption of capacity** (absence ≠ incapacity); diagnosis/label alone insufficient; capacity-AT-SIGNING + undue-influence screen on any directive |
| **Block the exit ramp** (let a valid order stand for years) | mandatory `valid_until` (never exceeding the T2 review cadence) + **fail-to-liberty auto-restore**; **steward bears clear-and-convincing burden** each review; ward-initiated petition the steward cannot gate or be counted against; `reversible_pending` MUST resolve or lapse |
| **Isolate-and-control** (sever counsel/comms) | **inalienable** ward-retained channel steward powers cannot revoke; ward's-champion in a distinct key, appointed by the court or named in the prior will (never steward/petitioner); community [CC 4.5.13](part_4_composition_governance.md#4.5.13) reverse-quorum standing as the backstop against out-of-band physical isolation; contact/visitation a protected non-transferable domain |
| **Self-deal / fee-farm** (the incentive that perpetuates capture) | scope excludes key custody/comms/restoration-gating; **steward never holds the ward's key**; self-benefiting transactions need the court's approval; capped compensation; every act `hard_case:*` and reviewer-audited |

**Why this is still 1+4 — and why the no-slavery wall still stands.** Adult-incapacity stewardship adds **zero new structural primitives**. The binding rides `delegates_to` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). Its lifecycle rides `supersedes` / `withdraws` ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1)). The trigger rides a reserved `scores` dimension, `capacity_assurance:*`, the exact sibling of the witness-reserved age-assurance ladder ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). That is reserved/non-reserved `scores`, with no new wire shape. Observability rides `hard_case:*`. Misattestation rides `moderation:*`, never `slashing:*` ([CC 3.1.9.2](part_3_the_namespace.md#3.1.9.2)). The adjudication is the court's, outside the wire. The Wise Authority's review of the row rides [CC 4.3](part_4_composition_governance.md#4.3). The exit ramp rides the reverse-quorum read **for liberty** ([CC 4.5.13](part_4_composition_governance.md#4.5.13)). The un-stewardable-adult rejection is **pierced narrowly and explicitly**, never dissolved ([CC 3.2](part_3_the_namespace.md#3.2)). The aperture admits **only** a per-domain-attested-incapacitated adult, **only** rooted in the court's order, **only** scoped to the loss, **only** with a mandatory expiry that cannot outrun review, and **always** failing open to sovereignty. It remains **responsible *for*, never holder *of***: a revocable, scoped, court-adjudicated fiduciary trust that a competent adult can never be placed under. This confirms path 1+4 ([CC 1.7](part_1_foundation.md#1.7)). It honours dignity and the stewardship value ([CC 1.13.2](part_1_foundation.md#1.13.2), [CC 1.14.6](part_1_foundation.md#1.14.6)).

### 3.4.13 `minor-protection` — Minor operation & protection — the child-safety rules (restrictive floor)

This section sets the protections for a person under 18. It answers seven questions, Q1 to Q7, each under its own heading below.

All seven ride existing CC primitives only:

- `delegates_to`, `supersedes` and `withdraws` ([CC 2.4.1](part_2_the_grammar.md#2.4.1));
- the guardianship clause ([CC 3.2](part_3_the_namespace.md#3.2));
- the age-assurance ladder ([CC 3.4.11](part_3_the_namespace.md#3.4.11));
- `content_class` and the protective gate;
- the `hard_case:*` open vocabulary.

**No new wire shape; 1+4 preserved.** Across all seven the entity holding a steward-binding is a *guardian* (responsible *for* a ward), never a holder *of* one.

**Vocabulary.** This section says **guardian** and **guardianship**. Guardianship of a minor and stewardship of an agent share one wire predicate and nothing else: the owner-binding `delegates_to` that `is_steward_bound` folds ([CC 3.2](#3.2)). A guardian is responsible for a person, and a steward holds an artefact. This document draws no analogy between them ([CC 1.13.2](part_1_foundation.md#1.13.2)). Where an adopter's code says "steward" or "stewardship" of a minor, read guardian and guardianship.

#### Q1 — Developmental bands & solo-autonomy threshold

Q1 sets the bands inside the `minor` band, and what a minor in each band may do alone.

| Band | Ages | Binary predicate | Action at community scope |
|---|---|---|---|
| `under_13` | under 13 | `minor` | guardian co-sign for any action |
| `13_15` | 13–15 | `minor` | guardian co-sign for any action; may have a narrower supervised envelope, no unsupervised solo action |
| `16_17` | 16–17 | `minor` | may act solo |
| `adult` | 18 or over | `adult` | not a minor |

**The binary predicate stays the trigger.** The structural `minor`/`adult` predicate of the guardianship clause and the age-assurance ladder are unchanged on the wire ([CC 3.2](part_3_the_namespace.md#3.2), [CC 3.4.11](part_3_the_namespace.md#3.4.11)). The **binary `minor`(<18)/`adult`(≥18) predicate** remains the structural trigger ([CC 3.2](#3.2)). It gates stewardship admission ([CC 3.2](part_3_the_namespace.md#3.2)) and the adult-content protective gate ([CC 3.4.11](part_3_the_namespace.md#3.4.11)).

**The finer bands.** Within the `minor` band a deployment MUST apply a graduated, capacity-sensitive capability envelope. The envelope is expressed as the finer `{band}` tokens the registered rows carry: `under_13`, `13_15`, `16_17` on `age_self_declared:band:{band}:v1` / `age_assurance:{level}:{band}:v1` ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). It is not a new prefix or primitive, so 1+4 is preserved. Each finer band implies `minor`. The finer granularity is a policy layer **above** the binary wire predicate, never a replacement of it. Minimum bands: **`under_13`, `13_15` (early-teen), `16_17` (older-teen), `adult` (18+)**. Autonomy MUST increase monotonically across bands; protections MUST NOT taper before 18.

**Acting alone.** The default solo-autonomy threshold MUST be **16**. Solo autonomy is acting alone at community scope without guardian co-sign. Under-13 and 13–15 MUST require guardian co-sign for any community-scope action. Band 13–15 MAY have a narrower *supervised* participation envelope (honouring voice rights) but MUST NOT have unsupervised solo action. Band 16–17 MAY act solo at community scope.

**Fail-secure.** Absence, "declined to state" and unknown assurance MUST resolve to the most-protective band (under-13, co-sign). This follows the rule "unknown = restricted" and the read-union protective default ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). A `self`-level row MUST NOT graduate a user up a band, because `self` is unfalsifiable ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). Graduating up requires a witness-reserved `age_assurance:*` row. So a person with no assurance on record uses their own and their family's scopes freely, and acts at community scope only with a guardian's co-sign or once a `provider`-rung row is on record. Such a person MAY still announce their node. The refusal of [CC 5.4.6](part_5_transport_substrate.md#5.4.6) binds a node carrying the occurrence of a person a row on record places in a minor band, and a person with no row is not one. This default is best effort given the age signals available. As privacy-respecting age signals become available they are adopted, and the rule may tighten.

**Assurance is the person's (normative).** An age-assurance row names the identity, never a device. A `provider`-rung signal obtained on any one device of a self roster assures the identity, and every key of that roster reads it ([CC 3.3.6.4](#3.3.6.4)). So a person whose desktop has no platform signal adds a phone to their roster, and the phone's platform age signal lifts the whole self. The signal speaks for the account on that device, so the rule rests on the roster being one person's devices.

**No estimation by the fabric (normative).** A node MUST NOT estimate a person's age from what they read, write or do. Estimation of that kind is profiling, which the under-18 baseline below forbids, and it needs data this section refuses to collect. A platform or a vendor that estimates attests its result at the `provider` rung and answers for it. A suspected misdeclaration is reported and adjudicated ([CC 3.4.11](#3.4.11)), never inferred.

**Why the default is the strictest (informative).** The default follows the law a deployment will meet. Verifiable parental consent is required below 13 (the Children's Online Privacy Protection Act, 15 U.S.C. 6501–6506, and 16 CFR Part 312). Consent-based processing of a child's data needs a parent's authorisation below a national age set between 13 and 16 (Regulation (EU) 2016/679, Article 8). A service that has not established a user's age with a certainty appropriate to the risk applies its protections for children to every user (the United Kingdom's Age Appropriate Design Code, standard 3). A provider owes minors a high level of privacy, safety and security and serves them no advertising based on profiling. It is not obliged to process additional personal data to assess whether a user is a minor (Regulation (EU) 2022/2065, Article 28). A child's best interests are a primary consideration and a child has the right to be heard (the United Nations Convention on the Rights of the Child, Articles 3 and 12, and General Comment No. 25). ISO/IEC 27566-1 frames age assurance by the confidence a use requires. Treating the unassured as the youngest, taking a platform's signal at the `provider` rung and estimating nothing is the reading of these that collects least.

**Under-18 baseline across all bands.** Every band under 18 has no profiling-based targeting, high-privacy/data-minimisation defaults, geolocation off and no engagement-maximising nudges. This holds regardless of how much autonomy a band grants.

**Tuning direction (one-way).** Guardian-tunability and jurisdiction-resolution MAY only raise protection (lower autonomy / older thresholds). The shipped default is the strict floor.

**Co-sign is paired with safeguarding.** Guardian co-sign MUST be paired with the WBD safeguarding path (Q4/Q7) for safeguarding-sensitive actions. The reason is that the guardian may be the threat actor.

**Verified-rung preference.** Where a verified rung is required, the substrate MUST prefer a **zero-leak proof**, ranked **above** full-ID-scan providers. One case that requires a verified rung is `content_class:adult` in a jurisdiction mandating age verification. An mDL `age_over_18` selective disclosure (ISO 18013-5), which proves adulthood without revealing identity, is a zero-leak proof. Such a proof is designed to serve an age-verification mandate and the anonymity posture together (ISO/IEC 27566 privacy-preserving age assurance, [CC 1.13.3.4](part_1_foundation.md#1.13.3.4)). Acceptable verified emitters: an mDL or wallet credential (`government` rung); a platform's declared age range or age signal, verified at the `provider` rung; vetted vendors.

#### Q2 — Jurisdiction

The Constitution MUST NOT build in a conflict-of-laws resolver. It MUST hard-code a **non-derogable child-protection floor** inherited by every deployment regardless of declared jurisdiction. The floor has six elements:

1. Anyone not age-assured to be ≥18 MUST be treated as a child, and with no assurance at all as under 13 ([CC 3.4.11](part_3_the_namespace.md#3.4.11) protective default; the fail-secure rule above; guardianship clause, [CC 3.2](part_3_the_namespace.md#3.2)). The fail-secure rule above states the one exception, the announcement of an unassured owner's node.
2. Treat-as-child-unless-assured is a floor, not a default a deployment may switch off.
3. Protective defaults (high-privacy, data-minimisation, no profiling ads to minors, no manipulative nudges, affirmative safeguarding escalation) are floor, not tunable.
4. Self-consent floor at **16**; guardian authorisation (a live guardianship `delegates_to`) below that.
5. **One-way ratchet (non-derogation clause):** the affiliations `jurisdiction[]` / `regulatory_profile` fields MAY only add stricter obligations (e.g., verifiable-parental-consent for under-13, local mandated-reporting duties, higher local majority). They MUST NEVER lower any element below the floor.
6. Claiming a permissive jurisdiction is never grounds to disable the floor. The burden of proof is on any party seeking less protection, and that burden cannot be met against the floor.

**A mis-declared jurisdiction.** A mis-declared `jurisdiction[]`/`regulatory_profile` MUST be detectable via attestation/audit (`hard_case:*`). It cannot breach the floor, because the floor is non-derogable.

**Local law against the floor.** Where local law conflicts with the floor (a demand harmful to the child), the child's best interests prevail. The demand triggers WBD, not automatic compliance.

**Amendment.** The floor itself MAY be ratcheted up by amendment, never down.

#### Q3 — Assurance rung: being a minor vs. being guardian of a minor (strict one-way ratchet on [CC 3.4.11](part_3_the_namespace.md))

Q3 says which assurance rung each of three claims rests on.

| Claim | Rung |
|---|---|
| to be a minor (enter protection) | `age_self_declared:band:minor:v1` suffices |
| to exit child protection (claim adult) | at least `age_assurance:provider:adult` |
| to be guardian of a minor | at least `age_assurance:provider:adult`, rising toward `age_assurance:government:*` for high-impact powers; and the guardianship relationship to that specific child verified |

**To be a minor (enter protection).** `age_self_declared:band:minor:v1` suffices. A child MUST NEVER be forced through provider/government assurance merely to be protected. This is a down-ratchet only: self-declaration MAY lower access / raise protection, never the reverse. Declaring minor MUST NOT result in more data collection or telemetry than declaring adult.

**To exit child protection.** To exit is to claim adult to unlock adult capability / `content_class:adult`. Self-declaration is insufficient: the claim MUST clear ≥ `age_assurance:provider:adult`. The reason is that `self` is unfalsifiable and sensitive spaces require a verified level ([CC 3.4.11](part_3_the_namespace.md#3.4.11)). All ambiguity resolves to the most-protective band (the fail-secure rule above; [CC 3.4.11](#3.4.11)).

**To be guardian of a minor.** A guardian holds power over a child via the guardianship `delegates_to` ([CC 3.2](part_3_the_namespace.md#3.2)). The guardian MUST be ≥ `age_assurance:provider:adult` as a floor, and the guardianship relationship to that specific child MUST be verified. Adulthood alone is necessary but not sufficient: a verified stranger is not a guardian. Verification is risk-proportional and MUST escalate toward `age_assurance:government:*` for high-impact guardian powers (export of the child's data, irreversible/financial actions, consenting on the child's behalf, unlocking A3/A4 capabilities).

**Guardian grants fail closed.** Guardian grants are revocable and re-attested via `supersedes`/`withdraws`. On any verification failure or ambiguity, guardian powers fail closed and the child's protective floor remains in force.

#### Q4 — Help/report path under guardian-less limbo

A guardian-less minor whose band is on record goes dark for general operation, fail-secure (guardianship clause, [CC 3.2](part_3_the_namespace.md#3.2)). The help/report channel is not a discretionary exception to that: it is a **NON-DEROGABLE floor**. The floor has five parts:

1. **Non-derogable:** the channel MUST remain available and MUST survive emergency shutdown, lockdown, and any operator/affiliation/jurisdiction opt-down. No deployment MAY disable it. A child is never silenced from seeking help.
2. **Hard sandbox / anti-circumvention:** the channel MUST expose only pre-vetted crisis, abuse-report, and Wise-Authority (WBD) functions. It has no general generation, no tool use and no capability spillover. The help-vs-operation gate is fail-secure: any ambiguity MUST resolve to report-only.
3. **Data-minimised:** the channel MUST collect/retain only the minimum to route/escalate, MUST NOT profile, MUST run no ads, MUST preserve confidentiality/anonymity to the maximum compatible with safe escalation.
4. **Guaranteed delivery:** fail-secure MUST mean the report reaches a standing mandated-report endpoint that the deployment names, even with no guardian present (offline-queue + escalation fallback receiver mandatory). That endpoint is not a Wise Authority seat, and the seat rule of [CC 4.3](part_4_composition_governance.md#4.3) is untouched. A typeable-but-undelivered form does not satisfy the floor. Each escalation emits a `hard_case:*` safeguarding signal (never silent).
5. **Duty-to-warn transparency:** the child MUST be told, age-appropriately, what is confidential and what triggers mandated escalation.

**Rate limits.** A rate limit MUST NOT drop a help request: it defers or queues, never silences.

**The duty to report is imposed, not deferred (normative).** The duty binds a moderator, a guardian, a co-guardian and the steward of an agent. Any of them who learns, through the record, a report, or the agent's own escalation, of harm to a child MUST route it without delay through this Q4 channel. The channel reaches the standing mandated-report endpoint the deployment names, and a Wise Authority where one is seated ([CC 4.3](part_4_composition_governance.md#4.3)). The routing is a signed act on the record. This is a federation duty in its own right. It is not one left to whatever a jurisdiction may compel under the Q2 ratchet, which only adds to it. Silence by a party under this duty is a breach the `slash` duty-holder may act on ([CC 4.5.5](part_4_composition_governance.md#4.5.5)). An agent whose steward is under this duty defers the report through WBD and does not wait for its steward's sign-off. The reason is that the child's interest is paramount over adult discretion (Q5, Q7).

#### Q5 — Non-overridable protective floor a guardian may never breach

**Governing test (overrides any enumerated list).** Any loosening of a minor's protections MUST be (a) demonstrably in the child's best interests; (b) time-bound; (c) logged via `hard_case:*` and auditable; (d) revocable; (e) default-revert to the strict floor on expiry/uncertainty/failure. Under (a) the interests are the child's, not the guardian's, co-guardian's, platform's, or engagement interest. If best-interest is not affirmatively shown, the loosening is void. Burden of proof is on the loosening. **No combination of guardian + guardian + child consent may breach the floor** (no stacked consent).

**Hard floor (never waivable):**

- *Scope/exposure:* no unilateral federation- or Commons-scope publish below the solo-autonomy threshold (Q1; 16 by default); not contactable/discoverable by unconnected adults; no precise geolocation exposure; profile private-by-default.
- *Privacy/data:* high-privacy + data-minimisation cannot be disabled; no profiling-by-default, no profiling-based advertising or recommender targeting of a known/assumed minor, no engagement-maximising dark patterns; no biometric/special-category collection.
- *Safety:* no disabling infohazard/CSAM protection; the affirmative safety-escalation + mandated-report path (grooming/solicitation, self-harm/suicide routing, CSAM detection+report, the hash tripwire at the public seam, an enabled watchlist at its group's seam) stays ON.
- *Age assurance:* cannot be waived to reclassify a teen as adult; treat-as-child-unless-assured; no entry to `content_class:adult` ([CC 3.4.11](part_3_the_namespace.md#3.4.11) gate).
- *Consent chain:* no waiving the guardianship `delegates_to` chain or the 16/guardian thresholds; protects the child even FROM the guardian.
- *Child's own rights:* the teen retains the confidential help channel of Q4, which no guardian or co-guardian may disable or surveil; retains the right to be informed of any loosening and to contest it and seek remedy via WBD. Protective settings the child controls MUST NOT be stripped by the guardian.

**A minor in a public room (normative).** A person a row on record places in a minor band takes part in a public room ([CC 3.2](#3.2) `public`) only through a guardian's seat. The guardian holds the seat and is the one on the room's public roster. The minor's own key is never on a public room's roster. What the minor says there is a row the guardian's key signs, and the guardian answers for it. A row the room serves MUST NOT name the minor's key or carry the minor's age band. The minor reads the room by asking the guardian's node, as any reader asks a member's node. The minor's own acceptance never counts at a public room's door. No node carrying the minor's occurrence carries a federation-scope owner-binding ([CC 5.4.6](part_5_transport_substrate.md#5.4.6)), so the joiner rule of [CC 4.4.3.6](part_4_composition_governance.md#4.4.3.6) refuses it. The floor above stays whole: in a public room only the guardian is discoverable, and an unconnected adult reaches the minor only through the guardian. This binds every minor band. A teen in `16_17` who acts solo at community scope speaks in a public room only by the guardian's signature. No standing grant of Q6 seats the teen's own key there, since contact with strangers is in its severity class.

#### Q6 — Standing pre-authorization vs. per-act co-sign

**Younger children (under-13, and 13–15 per Q1).** Per-act co-sign only: no standing pre-authorisation of any kind.

**Teens (16–17).** A guardian MAY grant a standing pre-authorisation, but only as a narrow affirmative opt-up above the Q5 floor (never a default) and only where it satisfies the Q5 best-interest governing test. That test overrides any enumerated list. The grant is carried on the *existing* `delegates_to` with `delegation_valid_until` ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). It is bounded on all six axes:

1. **Specificity:** each standing grant MUST cover exactly one capability class with explicit enumerated scope. Bundled/multi-class standing grants are prohibited.
2. **Term:** a hard maximum duration, set by the community's policy and named in the row, with no auto-renew. `delegation_valid_until` is a ceiling, not a renewing timer ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Expiry requires a fresh affirmative re-grant.
3. **Severity carve-out:** a reserved class of high-stakes widenings MUST always require per-act co-sign for everyone regardless of age and MUST NEVER be reachable by standing auth. The class is anything irreversible, anything at autonomy tier A3/A4 or safety-critical, and anything implicating contact-with-strangers, sexual/self-harm content, or mandated-reporting-adjacent categories.
4. **Transparency-makes-revocation-real:** every widening that fires under a standing grant MUST emit a per-act `hard_case:*` notification to the guardian plus an immutable audit entry. Instant revocation via `withdraws` remains.
5. **Capacity-grading:** breadth is graded to the teen's assessed band. The teen MUST co-affirm the grant (right to be heard). The grant MUST default-fail to per-act co-sign on any age-assurance uncertainty (treat-as-younger-on-doubt).
6. **Non-aggregation:** narrow standing grants MUST NOT be stacked to synthesise de-facto broad access. Total standing scope per teen is itself capped and reviewed.

**Revocation outranks the grant.** A revoked standing grant MUST be treated as strictly higher precedence than the grant under anti-rollback merge ([CC 2.7.7](part_2_the_grammar.md#2.7.7)). A partition-edge widening therefore cannot fire after revocation.

#### Q7 — Co-guardianship (M-of-N)

M-of-N co-guardianship is supported as a verified DAG over `delegates_to` (guardianship clause, [CC 3.2](part_3_the_namespace.md#3.2)). The minor is never orphaned while ≥1 live adult guardian remains. The authorisation model is explicitly **asymmetric, fail-secure**, in seven rules:

1. **Protective actions are unilateral:** any single live guardian MAY immediately tighten scope, narrow capabilities, or revoke exposure back to the strict floor. No consensus is required. Most-protective guardian always wins.
2. **Exposure-increasing actions require consensus:** scope-widening / capability-grant requires the full configured M-of-N co-sign (default: all live guardians; never fewer than 2 where N≥2; [CC 2.7.5](part_2_the_grammar.md#2.7.5)). The child's evolving-capacity assent is a required input where age-appropriate.
3. **Changing the guardian set is the highest bar:** adding a guardian, or removing one who has not withdrawn, requires M-of-N authorisation plus verification of parental responsibility (per Q3; [CC 2.7.5](part_2_the_grammar.md#2.7.5)). A guardian's own exit is rule 5. A contested party MUST NOT mint co-guardians to manufacture a quorum or dilute a pending protective veto.
4. **Fail-secure on quorum loss:** if live guardians < configured M, the child stays under guardianship (never orphaned) but scope auto-reverts to the strict floor. WBD is then triggered for guardian set re-establishment (emit `hard_case:*` guardian set-degraded). The child MUST NOT coast at a widened scope under a degraded or single-contested set.
5. **Revocation by one of N:** when a guardian withdraws their own binding (`withdraws`), that withdrawal is also their tightening under rule 1, and it lowers no count already met ([CC 2.7.5](part_2_the_grammar.md#2.7.5)). Where its authorising count does not hold among the remaining guardians, that scope narrows to the floor for every row that has the withdrawal in its past ([CC 2.7.7](part_2_the_grammar.md#2.7.7)).
6. **Conflict/deadlock → most-restrictive-wins + WBD, never default-open.**
7. **Safeguarding bypass:** there MUST always be a consensus-independent path to help: the Q4 help-path, which reaches the standing mandated-report endpoint, and WBD where a Wise Authority is seated. Co-guardianship then cannot be weaponised by an abusive guardian to trap a child. The child's best interests are paramount over adult dispute-resolution convenience.

### 3.4.14 `synthesis-disclosure` — Machine-generation disclosure — the attestation IS the marking (normative)

CEG's foundational act is attesting to a source: who signed these bytes, under what role, revocable by whom. Machine origin is therefore not a new thing to record. Where the producer is an agent, machine origin is *already* carried by the attesting key's role-set. Where the producer is a person, the existing `content_class` vocabulary already names it. This section makes carrying machine origin **mandatory rather than incidental**. Doing so closes the [CC 8.4.2](part_8_appendices.md#8.4.2) profile's open emit limb with **zero new wire surface** — no new primitive, no new envelope field, no new prefix family. It is designed to support a provider's machine-readable-marking obligation under EU AI Act Art. 50(2); whether it discharges that obligation is a legal question this document does not decide. 1+4 untouched.

**Definitions.** *Generated* — content wholly or substantially produced by an AI system. *Materially altered* — human-origin content whose meaning-bearing substance an AI system has altered (the Art. 50(4) deep-fake limb). *Assistive* — spell-check, grammar, formatting, transport re-encoding, lossless transcode, and other operations that do not substantially alter their input; explicitly NOT generation (R4).

**R1 — Class marking is universal (every attester).** A Contribution carrying generated content MUST carry `content_class:generated`; one carrying materially-altered content MUST carry `content_class:generated_modified` ([CC 3.3.12](part_3_the_namespace.md#3.3.12)). These are canonical additions to that family's existing open vocabulary — a documentation-only registry entry per [CC 4.5.1.1](part_4_composition_governance.md#4.5.1.1) axis-vocabulary discipline, NOT a new prefix. **`content_class` is not multimedia-scoped**: it applies to any Contribution carrying content, text included (the family already carries `news` / `educational` and its `cw_class` sibling already carries `nsfw_text`). Where the sub_kind's Source struct carries the AI-generation disclosure field ([CC 3.3.13](part_3_the_namespace.md#3.3.13) `image` / `audio` / `video` / `film`), that field MUST be populated. On an agent-attested Contribution an absent or unknown value of that field MUST resolve to *disclosed as generated* — fail-secure toward disclosure, mirroring the [CC 3.4.11](part_3_the_namespace.md#3.4.11) read-union protective default.

**R2 — Where the producer is an agent, the attestation is the marking.** A Contribution carrying content generated by a CIRIS agent MUST additionally be attested under a key whose `identity_type` ([CC 3.4.7.1](part_3_the_namespace.md#3.4.7.1)) contains `agent`. An agent MUST NOT publish generated content under a key that does not carry the `agent` role. Machine origin is thereby determinable from the signed envelope alone, by any reader, without trusting a self-declared flag: the marking is cryptographically bound to the producer and revocable on the same handle as every other claim. R1 remains binding on a human publisher of AI-generated content — the person's key stays the attester, and the class marking carries the origin.

**R3 — The marking MUST survive egress.** At a publish boundary where content leaves CEG for a non-CEG channel, the emitting node MUST re-express the marking in the destination's native machine-readable form. For media that form is the [CC 8.4.2.2](part_8_appendices.md#8.4.2.2) C2PA assertion (normative as of this section — that profile's `MAY` is promoted to `MUST` for generated media). For interactive text that form is the Art. 50(1) interaction-disclosure limb. Where a destination channel supports NO machine-readable marking, the node MUST still emit the human-legible disclosure AND MUST record the gap as a `hard_case:*` observation naming the channel. An unmarkable channel is a recorded exception, never a silent drop. A node MUST NOT strip a marking present on ingress.

**R4 — Do not mark what was not generated.** Assistive operations MUST NOT be marked. Marking everything is the same failure as marking nothing: a disclosure that fires on every spell-check carries no information and trains readers to ignore it. This bound is load-bearing, not a convenience — it is what keeps the marking a signal.

**R5 — False or stripped marking is a false attestation; the substrate still does not adjudicate.** Generated content published without the R1 marking by the party that generated it is a false attestation on the existing evidence floor. So is a marking stripped at egress. In either case the substrate observes and emits (`hard_case:*`), and the `slash` duty-holder owns the verdict — the same authority split as [CC 3.4.5](part_3_the_namespace.md#3.4.5) and the [CC 4.5.5](part_4_composition_governance.md#4.5.5) duty-holder rule. A downstream republisher that omits a marking it never received is an observation about the ingress path, not a verdict against the republisher: **the generator is the duty-holder**, which is also where Art. 50(2) puts the obligation.

**Conformance pin + public statement.** The R1–R2 path is **structural**: a CIRIS agent's federation identity is minted with `identity_type` containing `agent`, so every Contribution it attests is machine-origin by construction. The client renders agent-versus-human origin from the signed envelope — the disclosure *is* the attestation, read back, not a label the producer remembers to add. The R3 media form ([CC 8.4.2.2](part_8_appendices.md#8.4.2.2) C2PA emit) is normative **wherever generated media is published**, and it MUST ship in the same release that first publishes generated media. A deployment claiming CC conformance MUST be able to name the release in which its marking path ships. The claim resolves through the evidence registry, never by assertion: a conformance statement the pinned manifests cannot resolve is not one this document may cite.

## 3.5 `structure-inter` — Inter-attestation relations — the structural composition graph

Per [CC 2.5](part_2_the_grammar.md#2.5) Inter-attestation-relations axis, attestations relate to each other in eight ways. Four are structural primitives ([CC 2.4.1](part_2_the_grammar.md#2.4.1)); the other four are emergent from scalar composition. The point of the split is economy: only four relations need a privileged structural slot; the rest fall out of how scores compose, so the wire stays minimal.

| Relation | Realization |
|---|---|
| **Standalone** | Self-contained attestation; no `references_attestation_id`. |
| **Refers-to-prior** | Points to another attestation via `evidence_refs[]` or `context`; doesn't modify it. Emergent from independent positive scores on the same dimension+object. |
| **Supersedes-prior** | `supersedes` structural primitive ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). |
| **Contradicts-prior** | Emergent from negative score on a dimension where a prior positive exists. |
| **Withdraws-prior** | `withdraws` structural primitive ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). |
| **Recants-prior** | `recants` structural primitive ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). |
| **Clarifies-prior** | Emergent from updated score with refined context on the same dimension+object. |
| **Delegated** | `delegates_to` structural primitive ([CC 2.4.1](part_2_the_grammar.md#2.4.1)). |

### 3.5.1 `concurrent-write` — Concurrent-write precedence

When two structural composers race on the same `references_attestation_id`, consumers MUST compute a deterministic verdict using the following precedence ([CC 2.7.7](part_2_the_grammar.md#2.7.7)):

1. **`recants` outranks `withdraws` outranks `supersedes`** at the structural level. If the same attester emits multiple composers against the same prior attestation, `recants` wins regardless of `asserted_at` (a falsity admission cannot be subsumed by a retraction or replacement; [CC 2.7.7](part_2_the_grammar.md#2.7.7)).
2. **For same-type concurrent emissions by the same attester**: the composer with the largest `asserted_at` ([CC 2.6.2](part_2_the_grammar.md#2.6.2)) wins. The ranking applies among rows placed in **one audience** (the same `cohort_scope` target). A widening of one row into a different audience ([CC 2.4.1.1](part_2_the_grammar.md#2.4.1.1), `widened_at`) carries the prior's `asserted_at` and is a placement, never a competing successor, so widenings are not ranked against each other.
3. **For same-`asserted_at` ties**: the composer whose row's `attestation_id` is lowest, compared bytewise, wins, so every node orders the tie the same way. Both rows stay stored; the rank is read-time.
4. **For cross-attester emissions on the same `references_attestation_id`**: each attester's chain is evaluated independently; the consumer sees N parallel chains and applies [CC 4.4](part_4_composition_governance.md#4.4) policy ([CC 2.7.7](part_2_the_grammar.md#2.7.7)).

Structural composers are idempotent on the row's `attestation_id`: a replay of the same row is a no-op. A distinct row of the same type from the same attester on the same target is not a replay. Rules 2–3 rank it within its audience, so every node converges on the same winner whichever row it held first. The losing row is kept, not evicted.
