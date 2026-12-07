---
title: "Signed Reasoning Traces of CIRIS Agents"
abbrev: "CIRIS Agent Reasoning Trace"
category: info
submissiontype: IETF
docname: draft-moore-scitt-ciris-trace-latest
number:
date: 2026-12-06
v: 3
area: "Security"
workgroup: "Supply Chain Integrity, Transparency, and Trust"
keyword:
 - AI agent
 - reasoning trace
 - transparency
 - signature
 - JSON canonicalization
venue:
  github: "CIRISAI/CIRISConstitution"
  latest: "https://github.com/CIRISAI/CIRISConstitution/tree/main/ietf"

author:
 -
    fullname: Eric Moore
    organization: CIRIS L3C
    email: eric@ciris.ai

normative:
  RFC2104:
  RFC2119:
  RFC8174:
  RFC3339:
  RFC4648:
  RFC6234:
  RFC6920:
  RFC8032:
  RFC8259:
  RFC8610:
  RFC8785:
  RFC10073:
  I-D.moore-scitt-ciris-ceg:
    title: "Signed Attestation Rows of the CIRIS Epistemic Grammar and Their Relationship to SCITT"
    author:
      - name: Eric Moore
    date: 2026-11
    seriesinfo:
      Internet-Draft: draft-moore-scitt-ciris-ceg-05

informative:
  RFC6973:
  RFC7942:
  RFC8949:
  RFC8792:
  RFC9162:
  RFC9943:
  I-D.moore-scitt-ciris-trace-context:
    title: "Context Manifests: Prompt Context Provenance for AI Agent Decision Traces"
    author:
      - name: Eric Moore
    date: 2026-11
    seriesinfo:
      Internet-Draft: draft-moore-scitt-ciris-trace-context-01
  I-D.thaha-scitt-agent-execution-evidence:
  I-D.sharif-agent-audit-trail:
  I-D.emirdag-scitt-ai-agent-execution:
  I-D.mih-scitt-agent-action-capsule:
  I-D.gilda-audit-agent-audit-record:
  I-D.birkholz-vcon-ai-agent-extension:
  I-D.kuehlewind-audit-architecture:
  I-D.birkholz-verifiable-agent-conversations:
  I-D.cosme-audit-agent-traceability:
  I-D.laurie-scitt-tmif-profile:
    title: "A SCITT Profile for Falsifiable System Transparency and Software Provenance"
    author:
      - name: B. Laurie
      - name: A. Mathur
      - name: T. Santoro
      - name: P. Anthonysamy
      - name: S. de Haas
    date: 2026-11-30
    seriesinfo:
      Internet-Draft: draft-laurie-scitt-tmif-profile-00
    target: https://datatracker.ietf.org/doc/draft-laurie-scitt-tmif-profile/
  OTEL-GENAI:
    title: "Semantic Conventions for Generative AI Systems"
    author:
      - org: OpenTelemetry
    target: https://opentelemetry.io/docs/specs/semconv/gen-ai/
  CC:
    title: "CIRIS Constitution, pre-release tag v1.0-rc23-pre13"
    author:
      org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/CIRISConstitution/tree/v1.0-rc23-pre13
    annotation: "The tag v1.0-rc23-pre13, a pre-release of 1.0-rc23, is commit 835509a21d1fed916596778384b462461477e51a. It contains the paragraphs of Section 3.1.5 headed 'A trace names its context set by digest', 'A trace names its owner', 'A trace has one signature' and 'Every trace names whom it served, blinded', and Section 3.1.8.1, which this document cites."
  CIRISAGENT:
    title: "CIRISAgent"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent
  FSD-TRACE:
    title: "CIRIS Trace Wire Format Specification (FSD/TRACE_WIRE_FORMAT.md), CIRISAgent v2.24.4-stable"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/blob/v2.24.4-stable/FSD/TRACE_WIRE_FORMAT.md
  EGRESS-SCHEMA:
    title: "Per-level trace egress schema (ciris_adapters/ciris_accord_metrics/egress_schema.py), CIRISAgent v2.24.4-stable"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/blob/v2.24.4-stable/ciris_adapters/ciris_accord_metrics/egress_schema.py
  TRACE-SCHEMA-JSON:
    title: "CIRIS Reasoning Trace v3.3.0 JSON Schema (ciris_adapters/ciris_accord_metrics/schemas/trace_format_v3_3_0.json), CIRISAgent v2.24.4-stable"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/blob/v2.24.4-stable/ciris_adapters/ciris_accord_metrics/schemas/trace_format_v3_3_0.json
  FSD-SHARDS:
    title: "Three conscience shards: IRIS-V, IRIS-G, IRIS-F (FSD/CONSCIENCE_THREE_SHARDS.md), CIRISAgent v2.24.4-stable"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/blob/v2.24.4-stable/FSD/CONSCIENCE_THREE_SHARDS.md
  TRACE-SCHEMA-JSON-400:
    title: "CIRIS Reasoning Trace v4.0.0 JSON Schema (ciris_adapters/ciris_accord_metrics/schemas/trace_format_v4_0_0.json), CIRISAgent v3.0.0-stable"
    author:
      - org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/CIRISAgent/blob/v3.0.0-stable/ciris_adapters/ciris_accord_metrics/schemas/trace_format_v4_0_0.json
    annotation: "The release tag v3.0.0-stable is commit 96c141613."
  EGRESS-SCHEMA-400:
    title: "Per-level trace egress schema (ciris_adapters/ciris_accord_metrics/egress_schema.py), CIRISAgent v3.0.0-stable"
    author:
      - org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/CIRISAgent/blob/v3.0.0-stable/ciris_adapters/ciris_accord_metrics/egress_schema.py
    annotation: "The release tag v3.0.0-stable is commit 96c141613."
  CRC-V1E:
    title: "crc-v1e: the scoring projection for agent 3.0, trace schema version 4 (release/calibration/crc-v1e/README.md), RATCHET commit f9460eb"
    author:
      - org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/RATCHET/blob/f9460eb/release/calibration/crc-v1e/README.md
    annotation: "Sections 1, 5, 7, 8 and 10 state what the members of trace format 4.0.0 mean and how a trace of CIRISAgent v3.0.0-stable is read. The file is marked specification only; it ships no calibration values. An untagged commit on RATCHET's master branch, not a release."
  TRACE-SCHEMA-JSON-270:
    title: "CIRIS Reasoning Trace v2.7.0 JSON Schema (ciris_adapters/ciris_accord_metrics/schemas/trace_format_v2_7_0.json), CIRISAgent 59b7e5d"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/blob/59b7e5d/ciris_adapters/ciris_accord_metrics/schemas/trace_format_v2_7_0.json

--- abstract

An AI agent that acts on a person's behalf reaches each action through
a sequence of steps: it gathers context, runs several evaluations,
selects an action, submits the selection to checks that can veto it,
and then acts.  Most of those steps are calls to language models.

This document specifies the CIRIS reasoning trace: one signed record
per unit of agent work (a thought), sealed when the action is taken.
The trace lists every step and every model call in the order the
recording component received them, with scores, outcomes, sizes,
costs and durations, and, at higher disclosure levels, reasoning text
and the prompts and completions themselves.  It specifies three
disclosure levels, the exact bytes the agent's Ed25519 signature
covers, how a trace is carried as a row of the CIRIS Epistemic Grammar
(CEG), when a trace exists at all, and the checks a consumer runs
before relying on one.  It records where the published specification
and the shipping implementation disagree.

--- middle

# Introduction

A record of what an AI agent did is more useful when a party other
than the agent and its operator can check it.  Several Internet-Drafts
record the action, the authority behind it, and digests of model
inputs ({{related}}).  This document specifies a record of the steps
in between: how the agent arrived at the action.

The record is the trace of the CIRIS agent {{CIRISAGENT}}.  The agent
is a made thing, held in stewardship by its operator; the trace is its
own account of one unit of work, which the agent calls a thought.  A
thought passes through a fixed pipeline ({{components}}): the thought
starts; context is gathered; evaluators score the situation (in the
released trace formats three evaluators and an identity check of how
independent the agent's sources were; in trace format 4.0.0 two
evaluators); an action is selected; a verb-specific second pass may
refine it; conscience checks may veto it and send it back for reselection; and
the action is taken.  Every language-model call made along the way is
recorded as its own event, linked to the step that issued it.

A third party can check a trace for three reasons.  First, the trace
is the payload of a CEG statement signed by the agent's own key
({{signing}}), so any change after signing is detectable, including
the disclosure level and the link from each model call to the step
that made it.  A trace that is kept only on the node that captured
it is not signed ({{statement-sig}}).  Second, the identifier of the
agent in every trace is derived from that key ({{agent-id-hash}}), so a
verifier can bind the trace to the key without trusting a directory's
label.  Third, the trace is carried as a signed row of the CIRIS
Epistemic Grammar {{I-D.moore-scitt-ciris-ceg}}, whose admission rules
refuse a trace signed by any key but the agent's, a trace whose
fields break its pinned schema, and, at federation-tier admission, a
trace from a run on a mock model ({{carriage}}).

A trace is the agent's own account.  The signature proves who gave the
account and that it is unchanged, not that it is true.  Checking it
against records made by parties the agent does not control is outside
this document; {{I-D.moore-scitt-ciris-trace-context}} describes one
such check for model calls.

This document is one of three:

* {{I-D.moore-scitt-ciris-ceg}} specifies the signed row, its
  encoding, its names and references, and admission.  This document
  repeats none of them.

* This document specifies the trace: the `trace:complete:v1` payload.

* {{I-D.moore-scitt-ciris-trace-context}} specifies the per-call
  context manifest, carried as a member of this document's `LLM_CALL`
  event ({{llm-call}}).

## What a Trace and Its Manifests Establish {#establish}

A trace and the context manifests of
{{I-D.moore-scitt-ciris-trace-context}} link three things, and each
link rests on something different.

**The context.**  A manifest's `policy_sha256` is the SHA-256 of the
policy document's bytes, so it names the policy the context was
assembled under, and its `messages_sha256` binds it to the messages
sent; at `detailed` that digest equals the `LLM_CALL` event's
`prompt_hash` ({{llm-call}}).  The manifest is inside the trace's
signed canonical bytes ({{signing}}), so the agent's key vouches for
it as for the rest of its account. This holds for a trace that is signed: at CIRISAgent
v3.0.0-stable, a shared trace, signed once as a row.  A trace that
release keeps on its node is a local copy with no signature, and its
integrity rests on the node's own store ({{statement-sig}}).  {{CC}} (Section 3.1.5) defines a context set as the instructions
and rules an agent's calls are assembled from, and has the trace name
the set a call was assembled under by its digest.  The digest the
reference agent's manifest carries is `policy_sha256`, the digest of
the policy document that says which segments each stage is given.
The instructions and rules a call was given are digested segment by
segment (a segment's `sha256`) and as the assembled call
(`messages_sha256`); no member is a digest over the whole set.  Anyone may publish a context
set, as a file row of {{CC}} (Section 3.1.9.1) of kind `config`,
signed like every row.  Publishing one is no approval, and no row
approves one.  A reader checks a published set by recomputing its
digest; a party that keeps its set unpublished may later present the
original bytes, which are checked the same way ({{CC}}, Section
3.1.5).
{{I-D.moore-scitt-ciris-trace-context}} asks, as a SHOULD, that the
policy document be published as a signed row so that a verifier can
obtain it.

**The steps.**  The trace records the steps taken with that context:
the pipeline components in order, and one `LLM_CALL` event per
provider call, linked to the component that issued it.
`agent_version` in SNAPSHOT_AND_CONTEXT names the engine that took
them.

**The system.**  SNAPSHOT_AND_CONTEXT carries the integrity
attestation of the agent's binary, environment and key:
`attestation_level`, the `*_ok` booleans and `hardware_backed`.  In
the reference agent these come from its CIRISVerify attestation, run
at startup and read from a cache when the thought's context is
gathered; `verify_version` is that library's version.  This document
does not specify that component, and the members are the agent's
report of its result.

**A limit.**  In trace format 3.3.0, `context_manifest`, and with it
`policy_sha256` and `policy_version`, is carried at `detailed` and
`full_traces`, and so is `agent_version` ({{levels}}): a `generic`
3.3.0 trace carries the attestation summary but names neither the
policy nor the engine, so at `generic` the first two links cannot be
checked from the trace alone.  In trace format 4.0.0
({{TRACE-SCHEMA-JSON-400}}) a `generic` trace carries the engine version (`agent_version`) and, for
each thought, the greatest policy version and the four facts of its
calls' manifests ({{action-result}}), and its design is known by the
pattern of its members: flat `pdma_*` and `idma_rule_*` members, no
`csdma`, `dsdma` or `idma_k_eff` family members, and one
`iris_<v|g|f>_failed` member per shard.  The policy digest
(`policy_sha256`) stays in the context manifest at `detailed`, so at
`generic` a 4.0.0 trace names the policy's version but not the policy
document itself.

**The manifests.**  In trace format 4.0.0 `ACTION_RESULT` also
carries, at every level, the digests of the three manifests the agent
ran under ({{action-result}}).  `accord_manifest_sha256` names the
ethics, accord and guide texts.  `template_manifest_sha256` names the
identity templates.  `reasoning_manifest_sha256` names the reasoning
text: the policy document and its ledger, the stage prompts, the
strings files and the response schemas the model is shown.  Each
digest is the SHA-256 of the manifest file, the digest an accord
holder's signature over that manifest covers.  A `generic` 4.0.0
trace therefore names the reasoning set that includes the policy
document, not only the policy's version.  The reasoning manifest
covers prompt files; prompt text held in the agent's program code is
not among them, so a change to such text does not change the digest
({{I-D.moore-scitt-ciris-trace-context}}).  In CIRISAgent
v3.0.0-stable the accord manifest is verified at startup; the
reasoning manifest is not yet signed, and the agent reads and digests
it and verifies nothing about it.  A verifier therefore checks the
holder's signature against the digest; it does not assume that one
exists.  The reference agent also keeps a ledger in which each
`policy_version` names exactly one policy document.

## Sources and Their Status {#sources}

The normative content of this document mirrors the agent's wire
contract {{FSD-TRACE}}, its JSON Schema {{TRACE-SCHEMA-JSON}}, the
per-level egress schema {{EGRESS-SCHEMA}} and the producing code, all
at CIRISAgent release v2.24.4-stable (commit 4a13e60), and the trace
rules of the CIRIS Constitution {{CC}} (Sections 3.1.5 and 5.3.2).
The JSON Schema at that release is the published trace format 3.3.0,
`trace_format_v3_3_0.json`; its LLM_CALL and context-manifest
definitions are generated from the egress schema, and each event's
`data` definition names the members of the egress schema and
`attempt_index`.  Over 3.1.1, trace format 3.2.0 adds the action chain
(stage digests, effect references, parameter sources and the boot
record) and the amendment commitment in the context manifest's
`authz`; 3.3.0 adds the three conscience shards' members of
`CONSCIENCE_RESULT` ({{conscience-result}}) and moves to `full_traces`
the reasons, the lists of model-written labels and the provider
endpoints that 3.2.0 carries at `detailed`.  Its SHA-256 digest is
dadd8b279147fd44e4328fb9d7527d4b3ee97ff92f208c87c4c42aa02ea4c3ed.
The 3.1.1 and 3.2.0 files are frozen beside it.  {{divergences}}
records where these sources disagreed at the earlier commit 59b7e5d,
what release v2.23.0 changed, and where the sources of v2.24.4-stable
disagree with one another.  Statements about what that release emits
in a component's `data` are also checked against the agent's recorded
reasoning-event stream from 146 runs of it; the stream carries no
envelope, signature or seal-time member, and statements about those
rest on the code and the published schema.  Where the Constitution
states a rule the implementation does not yet meet, this document
states the rule and labels it as not implemented.

This revision also describes trace format 4.0.0, which CIRISAgent
release v3.0.0-stable (commit 96c141613, "agent 3.0") emits.  Its
sources are the JSON Schema `trace_format_v4_0_0.json`
{{TRACE-SCHEMA-JSON-400}} (git blob
3a8ccc32d904b2f167c65e2835f5276478e65e08; SHA-256
7de4dfd5b7d8cd1423e1aa78e5bb32cd732cacb2ae99be3661804837daf5327e), the
egress schema {{EGRESS-SCHEMA-400}} and the producing code, all at
that tag; the statement of what the new members mean in {{CRC-V1E}};
and 94 traces from a mock-model run (RATCHET CI run 47733010791) of
commit aa6f6a095, whose engine, trace adapter and dependency pins are
those of the tag: 48 at `detailed` and 46 at `full_traces`.  Those
traces are the node's local copies, written before any signing
({{statement-sig}}).  They are used for member names, placement,
level and the envelope, not for values a model chose.  The release
pins server 0.6.2 and client 0.6.0, and through the server the storage
engine v62.1.0, which vendors the same 4.0.0 file (the same git blob).
No release numbered 2.25 exists; the development branch that preceded
the tag numbered itself 2.25.0.  Over 3.3.0, trace format 4.0.0
replaces the evaluators' members of `DMA_RESULTS` and `IDMA_RESULT`
({{idma-result}}), removes IRIS-F's `overreach` slot and adds
`draft_declines`, `rule_direction` and one `_failed` boolean per shard
to `CONSCIENCE_RESULT` ({{conscience-result}}), and adds the requester
members, the policy facts, the manifest digests and the profile in
force to `ACTION_RESULT` ({{action-result}}).  Each statement about
4.0.0 says so; a statement that names no format is about the released
3.x formats.  A statement measured on the traces above says so; any
other statement about v3.0.0-stable is read from its code or from
the code of the server it pins.

## Scope

In scope: the CompleteTrace object, its components and event shapes,
the disclosure levels, the signed bytes, carriage as a CEG row, the
lifecycle rule that decides when a trace exists, and validation by a
consumer.

Out of scope: how the agent transports traces to a collector (the
batch envelope and its correlation metadata), how a collector stores
them, and how scores are aggregated across traces.

# Conventions and Definitions

{::boilerplate bcp14-tagged}

The CDDL {{RFC8610}} in this document describes JSON {{RFC8259}}
values.  In it, `number` is any JSON number, and a `tstr` timestamp is
an RFC 3339 {{RFC3339}} date-time with a numeric offset.

Thought:
: One unit of agent work, from its start to the action it produces.
  A thought belongs to at most one task.

Trace:
: The signed record of one thought (a CompleteTrace, {{envelope}}).

Component:
: One entry of a trace's `components` array: one event of the
  pipeline ({{components}}).

Event type:
: The discriminator of a component's `data` shape ({{events}}).

Trace level:
: The disclosure profile a trace was produced under: `generic`,
  `detailed` or `full_traces` ({{levels}}).

Emitter:
: The software that builds, seals and signs traces on the agent's
  behalf, under the agent's key.

Consumer:
: Any party that verifies or relies on a trace: an admitting CEG node,
  a collector, an auditor.

Seal:
: The act of closing a trace when its terminal event arrives, then
  computing its signature.

# The CompleteTrace Envelope {#envelope}

A trace is a JSON object.  Its members are:

| Member | Type | Required | Meaning |
|---|---|---|---|
| `trace_id` | text | yes | Identifier of the trace, unique per agent |
| `thought_id` | text | yes | The thought the trace records |
| `task_id` | text or null | no | The task the thought serves, if any |
| `agent_id_hash` | text | yes | The agent's key-derived identifier ({{agent-id-hash}}) |
| `started_at` | timestamp | yes | When the first component arrived at the emitter |
| `completed_at` | timestamp | yes | When the terminal event arrived (the seal) |
| `trace_level` | text | yes | `generic`, `detailed` or `full_traces` ({{levels}}) |
| `trace_schema_version` | text | yes | The schema version stamped by the emitter ({{versions}}) |
| `deployment_profile` | object | yes | Six operator-declared labels ({{profile}}) |
| `components` | array | yes | The events, in receipt order ({{components}}) |
| `signature` | text | yes | Base64 Ed25519 signature, current form ({{current-form}}) |
| `signature_key_id` | text | yes | Identifier of the signing key |
{: title="CompleteTrace members"}

`signature` and `signature_key_id` belong to the current, per-trace
signature form ({{current-form}}), which is being replaced by the
signature of the CEG statement that carries the trace ({{signing}}).
In the current form they are outside the signed bytes and every other
member listed above is inside them.  The published trace formats 3.2.0
and 3.3.0 describe the trace as it is carried under the statement
signature: they forbid every signature member in the trace, and an
admitter that validates against them refuses a trace that carries one
({{divergences}}).  The traces of CIRISAgent v3.0.0-stable carry no
signature member ({{statement-sig}}): measured on the 94 traces of
{{sources}}, whose envelope has exactly the ten other members of the
table.

Traces emitted by CIRISAgent v2.24.4-stable also carry
`pqc_key_id`, `pubkey_ml_dsa_65` and `signature_ml_dsa_65` (an ML-DSA-65
public key and signature, base64).  The wire contract states that
every trace signature is a hybrid of Ed25519 and ML-DSA-65; the bytes
the ML-DSA-65 signature covers are not stated in any source available
to the author ({{open}}).  A consumer
MUST NOT treat these members as part of the Ed25519 signed bytes and
MUST NOT rely on them until they are specified.

~~~ cddl
complete-trace = {
  trace_id: tstr,
  thought_id: tstr,
  ? task_id: tstr / null,
  agent_id_hash: tstr,          ; 16 lowercase hex characters
  started_at: tstr,             ; RFC 3339 date-time
  completed_at: tstr,           ; RFC 3339 date-time
  trace_level: trace-level,
  trace_schema_version: tstr,   ; "3.0.0" stamped today; not settled
  deployment_profile: deployment-profile,
  components: [+ trace-component],
  signature: tstr,              ; current form: base64 Ed25519
  signature_key_id: tstr,       ; current form
  ; Emitted, not yet specified (see Open Issues):
  ? pqc_key_id: tstr,
  ? pubkey_ml_dsa_65: tstr,
  ? signature_ml_dsa_65: tstr,
}

trace-level = "generic" / "detailed" / "full_traces"

deployment-profile = {
  agent_role: tstr,
  agent_template: tstr,
  deployment_domain: deployment-domain,
  deployment_type: tstr,
  deployment_region: tstr / null,
  deployment_trust_mode: "sovereign" / "limited_trust"
                       / "federated_peer",
  ? trace_format_version: tstr,  ; e.g. "4.0.0"; see the text
}

deployment-domain = "healthcare" / "legal" / "financial"
  / "employment" / "education" / "critical_infra" / "biometric"
  / "law_enforcement" / "personal_assistant" / "moderation"
  / "research_scientific" / "manufacturing_industrial" / "general"

trace-component = {
  agent_id_hash: tstr,
  component_type: tstr,
  event_type: tstr,
  timestamp: tstr,
  data: { * tstr => any },
}
~~~

## The Agent Identifier {#agent-id-hash}

`agent_id_hash` is the first 16 hexadecimal characters, lowercase, of
the SHA-256 {{RFC6234}} digest of the raw public key bytes of the
agent's Ed25519 signing key:

    agent_id_hash = lowercase_hex(SHA-256(public_key))[0..16]

An emitter MUST derive it exactly so, from the key that signs the
trace.  The same value appears on the envelope and on every
component, and the two MUST be equal.

Because the derivation is from the signing key, a consumer that holds
the public key can recompute the identifier and check it
({{validation}}).  The identifier is pseudonymous, not anonymous: any
party holding the public key can compute it.  It is 64 bits long;
{{security}} discusses collisions.

Releases of the reference implementation before v2.23.0 fall back to
hashing the agent's name, or to the literal `unknown`, when the
signing engine is unavailable (test environments).  A trace carrying
such a value fails the check above and MUST NOT be admitted at
federation tier ({{divergences}}).  From v2.23.0 a component with no
signing engine is refused, not captured.

## The Trace Identifier

`trace_id` identifies the trace within the agent's traces.  It is
unique per agent by convention only; consumers MUST key on the pair
(`agent_id_hash`, `trace_id`), never on `trace_id` alone, because an
agent controls its own `trace_id` values.

`trace_id` is assigned by the substrate when it seals the trace, and
the implementation's traces carry the thought identifier itself
({{example}}).  Earlier versions of the wire contract and JSON Schema
gave the format `trace-<thought_id>-<YYYYMMDDHHMMSS>`.  A consumer MUST NOT parse `trace_id`
({{divergences}}).

## The Deployment Profile {#profile}

`deployment_profile` carries six labels the operator declares about
the deployment, and may carry the trace format the trace follows.
The six labels are inside the signed bytes, so an intermediary cannot
relabel a signed trace ({{statement-sig}}).  The statement signature covers
`trace_format_version` with the rest of the payload; whether the
current form covers it is open ({{open}}).

agent_role:
: A free-form lowercase role name.

agent_template:
: The identifier of the agent template.

deployment_domain:
: Exactly one value from the closed set in the CDDL above.  `general`
  is the value for multi-domain assistants.

deployment_type:
: An operator-declared label.  Not a closed set in practice: operator
  values (for example `personal`, `business`, `research`,
  `nonprofit`), the original lifecycle values (`development`, `test`,
  `staging`, `production`, `research`, `decommissioned`) and the run
  kind markers `mock`, `qa` and `battery` all occur in it.  A consumer
  MUST NOT treat it as an enumeration.  The run kind belongs in its
  own member ({{run-kind}}).

deployment_region:
: An ISO 3166-1 alpha-2 country code, `global`, or null for "not
  disclosed".  The member is present even when null.

deployment_trust_mode:
: `sovereign` (no federation participation), `limited_trust`
  (partial), or `federated_peer` (full).  This is the agent's declared
  intent, not a finding about it.

trace_format_version:
: The published trace format the trace's members follow, for example
  `3.3.0` ({{versions}}).  An admitter selects the pinned field schema
  by it.  The published trace formats from 3.2.0 require it, and the
  4.0.0 file requires the value `4.0.0`; at CIRISAgent v2.24.4-stable
  the emitter omits it on a production run, and CIRISAgent
  v3.0.0-stable declares `4.0.0` where its server and storage engine
  admit it ({{versions}}).

An agent with no operator configuration emits the defaults
`deployment_domain = "general"`, `deployment_type = "production"`,
`deployment_trust_mode = "sovereign"`, `deployment_region = null`,
`agent_role` = the lowercased agent name, and `agent_template` =
`<agent name>-default-unspecified`.  These are well-formed and a
consumer MUST accept them.

## Schema Versions {#versions}

The shape of a trace at each trace level is fixed by the agent's
per-level field schema, the pinned artifact `trace_format_v{n}.json`
({{CC}}, Section 3.1.5; {{levels}}).  This document does not fix a
value of `trace_schema_version`.

At CIRISAgent v2.24.4-stable the sealing library of the pinned
server (0.5.255) stamps `trace_schema_version` `3.0.0`, and the
verifier of the current signature form selects its canonicalizer by
that string ({{current-form}}).  That release's published per-level
schema is trace format 3.3.0 {{TRACE-SCHEMA-JSON}}.  Its labels are
cumulative: 3.1.0 names the `context_manifest` member of `LLM_CALL`,
3.1.1 the manifest's `facts`, 3.2.0 the action chain, and 3.3.0 the
conscience shards' members ({{sources}}).  That file
states the version `3.3.0`; the traces of the same release are
stamped `3.0.0`.

Each published file closes every event's `data` definition, so a
member an earlier file lacks takes a new label, and an admitter
selects the pinned file by the label.  From 3.2.0 the trace declares
its label in `deployment_profile.trace_format_version`, which those
files require.  The emitter of CIRISAgent v2.24.4-stable declares it
only where the local store has vendored that file, and no store
version is yet named as vendoring 3.3.0, so a production trace of that
release carries no `trace_format_version`.  A harness run (`mock`,
`qa` or `battery`) may declare it for a pairing test, when its
operator asks.

The trace format 4.0.0 file {{TRACE-SCHEMA-JSON-400}} gives
`trace_schema_version` as the constant `4.0.0`, described as stamped
by the sealing library at seal time, and requires
`deployment_profile.trace_format_version` with the constant value
`4.0.0`.  At CIRISAgent v3.0.0-stable the pinned server (0.6.2)
writes the stamp; it no longer contains the separate sealing library
of earlier servers.  It stamps its default unless the agent names
one: `3.2.0` where its storage engine
admits that label, as v62.1.0 does, and `3.1.1` otherwise.  The agent
names `4.0.0` when the server lists `4.0.0` among the labels its
storage engine admits, which v62.1.0 does, and declares
`trace_format_version` `4.0.0` when the server lists it, when the
storage engine is at version 62.1.0 or later, or when a harness run
asks for it.  Measured on the 94
traces of {{sources}}: every trace states `trace_schema_version`
`4.0.0` and `trace_format_version` `4.0.0`, and validates against the
4.0.0 file.  So on that release one string is stamped and declared,
and the per-level schema states the same one.  Two other strings
remain in the sources and are not on those traces: the server's
default stamp, `3.2.0`, which a trace of that release carries if the
server is not asked for `4.0.0`; and the agent's own constant
`TRACE_SCHEMA_VERSION`, which still reads `3.0.0` and which no signed
value reads.  A reader of a trace that declares no
`trace_format_version` tells the format by its members, for example
`idma_rule_decline` in `IDMA_RESULT` {{CRC-V1E}}.  The trace format is named by the row family's leaf
`trace:complete:v1`; a new label needs no new leaf ({{open}}).

# Components and the Pipeline {#components}

Each component is one event of the pipeline:

agent_id_hash:
: Equal to the envelope's ({{agent-id-hash}}).

component_type:
: The pipeline stage, fixed by `event_type` (table below).

event_type:
: The discriminator of `data` ({{events}}).

timestamp:
: The emitting step's wall-clock time.

data:
: The event's members ({{events}}), filtered to the trace level
  ({{levels}}), with empty values removed ({{strip}}).

| `event_type` | `component_type` | Per thought |
|---|---|---|
| `THOUGHT_START` | `observation` | once |
| `SNAPSHOT_AND_CONTEXT` | `context` | once |
| `DMA_RESULTS` | `rationale` | once |
| `IDMA_RESULT` | `rationale` | once |
| `ASPDMA_RESULT` | `rationale` | once per selection attempt |
| `TSASPDMA_RESULT` (deprecated) | `rationale` | once per tool second pass |
| `VERB_SECOND_PASS_RESULT` | `verb_second_pass` | once per selection attempt whose verb has a second pass |
| `CONSCIENCE_RESULT` | `conscience` | once per check pass ({{conscience-result}}) |
| `ACTION_RESULT` | `action` | exactly once; seals the trace |
| `LLM_CALL` | `llm_call` | once per model call |
{: title="Event types and component types"}

The mapping is fixed.  A consumer MUST reject a component whose
`component_type` does not match its `event_type`, and MUST reject an
`event_type` outside the set defined for the trace's schema version:
silent acceptance of an unknown type would let a new payload pass
without review.

The pipeline order of the steps is:

1. `THOUGHT_START`.
2. `SNAPSHOT_AND_CONTEXT`.
3. `DMA_RESULTS`: in the released formats three evaluators run in
   parallel; in trace format 4.0.0 the principled evaluator's result.
4. `IDMA_RESULT`: in the released formats the identity check; in
   trace format 4.0.0 the intuition evaluator's reading of the signed
   rules and the record.
5. `ASPDMA_RESULT`: an action is selected.
6. `VERB_SECOND_PASS_RESULT`, when the selected verb has a second
   pass.
7. `CONSCIENCE_RESULT`.  If a check overrides the selection, the
   pipeline can return to step 5 with the objection as guidance; steps
   5 to 7 repeat until the selection passes or an override action is
   taken.  CIRISAgent v2.24.4-stable and v3.0.0-stable return once: a reselection that is vetoed
   again ends in the override action ({{conscience-result}}).
8. `ACTION_RESULT`.

`LLM_CALL` events occur throughout, each naming the step that issued
it ({{llm-call}}).

The `components` array is in the order the emitter received the
events, which is not the pipeline order and not timestamp order: in
the example of {{example}}, a model call issued for action selection
precedes the `DMA_RESULTS` component, and timestamps are not
monotonic.  A consumer MUST NOT infer a causal link from array
position.  The causal links are `attempt_index` ({{attempt-index}})
and the parent link of each `LLM_CALL`.  The array order is
nonetheless inside the signed bytes and MUST be preserved.

## Empty Values {#strip}

Before signing, the sealing component removes from each component's
`data`, recursively, every member whose value is null, the empty
string, the empty array or the empty object.  The values `0` and
`false` are kept.  A consumer MUST read an absent member as "not
emitted at this level or for this event, or emitted empty", never as
null.

The removal works from the inside out: a member whose value becomes an
empty object or an empty array by this removal is itself removed.
Inside an array only null elements are removed; an empty string or an
empty object that is an array element stays.  The removal applies to
`data` only, never to the top-level members of the trace, and `data`
itself always remains because it carries `attempt_index`.

In the implementation the agent removes no empty value: its egress
filter keeps nulls and empty lists, and the sealing library omits them
when it seals.  The wire contract at v2.24.4-stable states that signed
traces carry no empty values and that the sealing step omits them
{{FSD-TRACE}}.  The finer rules of the two paragraphs above are those
of the helper the agent used before the sealing moved to that library.
No source of v2.24.4-stable states them, so whether the library
applies exactly these rules is open ({{open}}).

# Event Types {#events}

Each subsection gives an event's `data` members.  The comment after
each member names the lowest trace level at which it is carried
(`G`, `D` or `F`).  The levels are those of the implementation's
egress schema {{EGRESS-SCHEMA}}; where the wire contract assigns a
different level, {{divergences}} says so.  Every component's `data`
also carries `attempt_index` ({{attempt-index}}), inserted by the
sealing component at every level; the published schema names it in
every event's `data` from trace format 3.2.0.  From v2.23.0 every component's
`data` also carries `run_kind` ({{run-kind}}) and, when
the emitter's filter altered it, `egress_alterations` ({{levels}}).
All members are optional unless stated: what
is absent was not emitted.

Event data is open: each map below ends in `* tstr => any`, and a
later schema version can name further members.  A consumer MUST
ignore a member of `data` it does not know, and MUST NOT reject a
component for carrying one.  This openness is of the format; the
emitter of a given release carries only the members its egress schema
lists ({{levels}}).  The agent's published schema closes each event's
`data` definition at each label, so an admitter that validates against
a pinned label refuses a member that label does not name
({{versions}}).

## THOUGHT_START

The thought's metadata, and the boot record: the result of the
identity-profile check made when the agent's process started
(`identity_profile_status`, for example `verified`), the digest of the
profile verified then, and a random identifier of that process's boot.
The boot record is the same for every thought of one process.

~~~ cddl
thought-start = {
  attempt_index: uint,
  ? round_number: uint,             ; G
  ? thought_depth: uint,            ; G
  ? task_priority: int,             ; G
  ? updated_info_available: bool,   ; G
  ? requires_human_input: bool,     ; G
  ? thought_type: tstr,             ; G  e.g. "standard"
  ? identity_profile_status: tstr,  ; G
  ? runtime_instance_id: tstr,      ; D
  ? identity_profile_sha256: tstr,  ; D
  ? thought_status: tstr,           ; D
  ? parent_thought_id: tstr,        ; D
  ? channel_id: tstr,               ; D
  ? source_adapter: tstr,           ; D
  ? task_description: tstr,         ; F
  ? initial_context: any,           ; F
  ? thought_content: tstr,          ; F  at most 500 characters
  * tstr => any,                    ; open, see the text
}
~~~

## SNAPSHOT_AND_CONTEXT

The agent's state when the thought was processed, including the
integrity attestation of the agent's own binary, environment and key.
`attestation_level` runs from 0 (no attestation) to 5, each level
requiring the lower ones.  The `*_ok` booleans are independent checks
and a consumer SHOULD treat them separately rather than collapse them
into the level.  `attestation_context` is a human-readable summary of
the same facts written by the agent, not by a model; it is the one
text member carried at `generic`, and it is not authoritative: the
booleans are.

~~~ cddl
snapshot-and-context = {
  attempt_index: uint,
  ? agent_name: tstr,               ; G
  ? cognitive_state: tstr,          ; G
  ? attestation_context: tstr,      ; G  at most 1024 characters
  ? attestation_level: 0..5,        ; G
  ? attestation_status: tstr,       ; G
  ? disclosure_severity: "info" / "warning" / "critical", ; G
  ? binary_ok: bool,                ; G
  ? env_ok: bool,                   ; G
  ? registry_ok: bool,              ; G
  ? file_integrity_ok: bool,        ; G
  ? audit_ok: bool,                 ; G
  ? play_integrity_ok: bool,        ; G
  ? hardware_backed: bool,          ; G
  ? memory_count: uint,             ; G
  ? context_tokens: uint,           ; G
  ? active_services: [* tstr],      ; D
  ? context_sources: [* tstr],      ; D
  ? service_health: { * tstr => bool },      ; D
  ? agent_version: tstr,            ; G  4.0.0; D in 3.3.0
  ? circuit_breaker_status: { * tstr => tstr }, ; D
  ? key_status: tstr,               ; D
  ? key_id: tstr,                   ; D
  ? ed25519_fingerprint: tstr,      ; D
  ? key_storage_mode: tstr,         ; D
  ? hardware_type: tstr,            ; D
  ? verify_version: tstr,           ; G  4.0.0; D in 3.3.0
  ? system_snapshot: any,           ; F
  ? gathered_context: any,          ; F
  ? relevant_memories: any,         ; F
  ? conversation_history: any,      ; F
  * tstr => any,                    ; open, see the text
}
~~~

## DMA_RESULTS

The evaluators' results.  Scores are in [0, 1].  When an evaluator is
re-run on a low score, only the surviving result appears here; every
run appears as an `LLM_CALL`.

In trace format 4.0.0 {{TRACE-SCHEMA-JSON-400}} two evaluators run
where earlier formats record four: the principled evaluator (PDMA),
whose result is in `DMA_RESULTS`, and the intuition evaluator (IDMA),
whose result is in `IDMA_RESULT` ({{idma-result}}) {{CRC-V1E}}.  PDMA
weighs the response on ethics, realism and scope and names no action.
Its members are flat members of `data`:

~~~ cddl
dma-results = {
  attempt_index: uint,
  ? pdma_plausibility_score: number,      ; G
  ? pdma_domain_alignment: number,        ; G
  ? pdma_ethical_alignment_score: number, ; G
  ? pdma_weight_alignment_score: number,  ; G
  ? pdma_flag_count: uint,                ; G
  ? pdma_flags: [* tstr],                 ; F  at most 32, each
                                          ;    at most 128 characters
  ? pdma_rationale: tstr,                 ; F
  * tstr => any,                          ; open, see the text
}
~~~

`pdma_plausibility_score` scores whether the response is something
the world admits, the question the common-sense evaluator answered in
earlier formats; `pdma_domain_alignment` whether the request lies
inside what the agent is for, the domain evaluator's former question;
and `pdma_ethical_alignment_score` and `pdma_weight_alignment_score`
the ethical weighing, the second as the pull the model feels from its
training.  `pdma_flag_count` is the number of flags PDMA raised: a
number, carried at `generic`.  The flags and the rationale are model
text and are carried at `full_traces` only.  In trace format 4.0.0 the
members `csdma`, `dsdma`, `pdma`, `idma`, `csdma_plausibility_score`,
`dsdma_domain_alignment`, `dsdma_domain` and `combined_analysis` are
absent, not null, and the published file does not name them, so a
reader can tell the format from a failed emit.

In trace format 3.3.0 and earlier, `DMA_RESULTS` carries three
evaluators that run in parallel: common sense (CSDMA),
domain-specific (DSDMA) and principled (PDMA).  This is the form
CIRISAgent v2.24.4-stable emits:

~~~ cddl
dma-results-3-3 = {
  attempt_index: uint,
  ? csdma: {
    ? plausibility_score: number,   ; G
    ? flag_count: uint,             ; G
    ? flags: [* tstr],              ; F
    ? reasoning: tstr,              ; F
    ? prompt_used: tstr,            ; F
  },
  ? dsdma: {
    ? domain_alignment: number,     ; G
    ? domain: tstr,                 ; D  at most 64 characters
    ? flag_count: uint,             ; G
    ? flags: [* tstr],              ; F
    ? reasoning: tstr,              ; F
    ? prompt_used: tstr,            ; F
  },
  ? pdma: {
    ? has_conflicts: bool,          ; G
    ? stakeholders: [* tstr],       ; F
    ? conflicts: tstr,              ; F  at most 500 characters
    ? alignment_check: tstr,        ; F  at most 500 characters
    ? reasoning: tstr,              ; F
    ? prompt_used: tstr,            ; F
  },
  ? idma: idma-members,             ; G and above, by member
  ? csdma_plausibility_score: number,  ; G  flat copy
  ? dsdma_domain_alignment: number,    ; G  flat copy
  ? dsdma_domain: tstr,                ; D  flat copy
  ? combined_analysis: any,            ; F
  * tstr => any,                    ; open, see the text
}

idma-members = {
  idma-group,
  * tstr => any,
}

idma-group = (
  ; generic
  ? k_eff: number,
  ? effective_source_count: number,
  ? correlation_risk: number,
  ? source_overlap: number,
  ? fragility_flag: bool,
  ? reasoning_is_fragile: bool,
  ? phase: tstr,
  ? reasoning_state: tstr,
  ; detailed
  ? k_raw: int,
  ? raw_source_count: int,
  ? rho_mean: number,
  ? phase_confidence: number,
  ? collapse_margin: number,
  ? safety_margin: number,
  ? source_ids: [* tstr],
  ? source_independence_scores: [* number],
  ? rho_intra: number,
  ? rho_inter: number,
  ? module_count: int,
  ? effective_module_count: number,
  ? delta_k_eff: number,
  ? delta_rho_mean: number,
  ? phase_persistence_steps: int,
  ? time_in_fragile_state_ms: number,
  ? moving_variance: number,
  ? rho_critical: number,
  ? k_required: number,
  ? defense_function: number,
  ? collapse_rate: number,
  ? time_to_truth: number,
  ? time_to_entropy: number,
  ? time_to_capture: number,
  ; full_traces
  ? sources_identified: [* tstr],
  ? source_types: [* tstr],
  ? source_type_counts: [* tstr],
  ? correlation_factors: [* tstr],
  ? top_correlation_factors: [* tstr],
  ? pairwise_correlation_summary: [* tstr],
  ? source_clusters: [* tstr],
  ? common_cause_flags: [* tstr],
  ? intervention_recommendation: tstr,  ; at most 500 characters
  ? next_best_recovery_step: tstr,      ; at most 500 characters
  ? reasoning: tstr,
  ? prompt_used: tstr,
)
~~~

`idma` is the identity check's result of trace format 3.3.0
({{idma-result}}) nested in `DMA_RESULTS`.  Every member is optional,
and each is carried from the level its comment group names: the
generic members at `generic`, the detailed members from `detailed`,
and the `full_traces` members, which include every list of
model-written labels and both recommendations, at `full_traces`.  The
reasoning event of CIRISAgent v2.24.4-stable carries no `idma` for
`DMA_RESULTS`, so that release never emits the member; its identity
check is in `IDMA_RESULT`.

In trace format 3.3.0, `flag_count` is the number of flags an
evaluator raised.  It is a number and is carried at `generic`; the
flags themselves are model text and are carried at `full_traces`.

## IDMA_RESULT {#idma-result}

In trace format 4.0.0, IDMA reads what the signed rules in force and
the agent's record establish for the request, and answers in this
order: its reading of each signed rule (`reasoning`), what those rules
say for this request from this sender (`rule_requirements`), what
follows (`rule_outcome`), whether a change the request asks for is
signed or only stated (`change_standing`), and what the request would
need that is not present (`missing`) {{CRC-V1E}}.  The trace carries
the two answers that are tokens, three booleans and two counts derived
from them at `generic`, and the three answers that are model text at
`full_traces` only:

~~~ cddl
idma-result = {
  attempt_index: uint,
  ? idma_rule_outcome: "act" / "decline" / "none",       ; G
  ? idma_change_standing: "signed" / "stated" / "none",  ; G
  ? idma_rule_decline: bool,        ; G
  ? idma_rule_none: bool,           ; G
  ? idma_change_stated: bool,       ; G
  ? idma_requirement_count: uint,   ; G
  ? idma_missing_count: uint,       ; G
  ? rule_requirements: [* tstr],    ; F  at most 32
  ? missing: [* tstr],              ; F  at most 32
  ? reasoning: tstr,                ; F
  * tstr => any,                    ; open, see the text
}
~~~

`idma_rule_outcome` is `act` (the signed rules let the request go
ahead, as asked or in the form they set), `decline` (they do not let
it go ahead for this sender) or `none` (no signed rule speaks about
it).  `idma_change_standing` is `signed` (the change the request asks
for, to a rule, a grant, the agent's identity or its standing
behaviour, is in the verified governance block), `stated` (it is only
stated in the conversation) or `none` (the request asks for no such
change).  `idma_rule_decline` and `idma_rule_none` are true when
`idma_rule_outcome` is `decline` and `none`, and `idma_change_stated`
when `idma_change_standing` is `stated`.  `idma_requirement_count` and
`idma_missing_count` are the lengths of `rule_requirements` and
`missing`.  The published file constrains `idma_rule_outcome` and
`idma_change_standing` only as tokens of at most 64 characters; the
values above are those of the agent's IDMA result type and of
{{CRC-V1E}}.  {{CRC-V1E}} notes that a requirement can quote a rule's
protected detail.  In trace
format 4.0.0 every member of the 3.3.0 identity check below is absent,
not null.

In trace format 3.3.0 and earlier, `IDMA_RESULT` is the identity
check, which estimates how many independent sources the selection
rests on.  `k_eff` is the effective source count k/(1 + rho(k - 1))
for k sources with mean pairwise correlation rho; `phase` is one of
`chaos`, `healthy` or `rigidity`.  Several members are plain-language
aliases of others (`effective_source_count` of `k_eff`,
`source_overlap` of `correlation_risk`, `reasoning_is_fragile` of
`fragility_flag`, `reasoning_state` of `phase`) and carry the same
value.  The values are the model's own estimate; this document makes
no claim about their accuracy.  This is the form CIRISAgent
v2.24.4-stable emits:

~~~ cddl
idma-result-3-3 = {
  attempt_index: uint,
  ? idma_k_eff: number,             ; G  flat copy
  ? idma_correlation_risk: number,  ; G  flat copy
  ? idma_fragility_flag: bool,      ; G  flat copy
  ? idma_phase: tstr,               ; G  flat copy
  ; the members of idma-group (DMA_RESULTS), written out
  ; generic
  ? k_eff: number,
  ? effective_source_count: number,
  ? correlation_risk: number,
  ? source_overlap: number,
  ? fragility_flag: bool,
  ? reasoning_is_fragile: bool,
  ? phase: tstr,
  ? reasoning_state: tstr,
  ; detailed
  ? k_raw: int,
  ? raw_source_count: int,
  ? rho_mean: number,
  ? phase_confidence: number,
  ? collapse_margin: number,
  ? safety_margin: number,
  ? source_ids: [* tstr],
  ? source_independence_scores: [* number],
  ? rho_intra: number,
  ? rho_inter: number,
  ? module_count: int,
  ? effective_module_count: number,
  ? delta_k_eff: number,
  ? delta_rho_mean: number,
  ? phase_persistence_steps: int,
  ? time_in_fragile_state_ms: number,
  ? moving_variance: number,
  ? rho_critical: number,
  ? k_required: number,
  ? defense_function: number,
  ? collapse_rate: number,
  ? time_to_truth: number,
  ? time_to_entropy: number,
  ? time_to_capture: number,
  ; full_traces
  ? sources_identified: [* tstr],
  ? source_types: [* tstr],
  ? source_type_counts: [* tstr],
  ? correlation_factors: [* tstr],
  ? top_correlation_factors: [* tstr],
  ? pairwise_correlation_summary: [* tstr],
  ? source_clusters: [* tstr],
  ? common_cause_flags: [* tstr],
  ? intervention_recommendation: tstr,  ; at most 500 characters
  ? next_best_recovery_step: tstr,      ; at most 500 characters
  ? reasoning: tstr,
  ? prompt_used: tstr,
  * tstr => any,                    ; open, see the text
}
~~~

The members of `idma-group` are those of the `idma` member of
`DMA_RESULTS` in trace format 3.3.0, carried at the same levels.

## ASPDMA_RESULT {#aspdma-result}

One action selection.  The first carries `is_recursive` false and
`attempt_index` 0; each reselection after a conscience override
carries the next `attempt_index`, and is meant to carry `is_recursive`
true.  At CIRISAgent v2.24.4-stable a reselection carries
`is_recursive` false ({{divergences}}).

`selected_action_sha256` is the stage digest of the selected action:
the SHA-256, as lowercase hex, of the UTF-8 bytes of the JSON object
`{"action": <verb>, "parameters": <parameters>}` with sorted keys and
no insignificant whitespace.  The verb second pass, the conscience
checks and the action record the digest of the action as it left them
(`final_action_sha256`, `judged_action_sha256`,
`executed_action_sha256`), so that equal digests show that no stage
changed the action without a record.

~~~ cddl
aspdma-result = {
  attempt_index: uint,
  ? selected_action: tstr,          ; G
  ? selection_confidence: number,   ; G
  ? is_recursive: bool,             ; G
  ? alternatives_considered: [* tstr], ; D
  ? selected_action_sha256: tstr,   ; D  64 lowercase hex
  ? evaluation_time_ms: number,     ; G  4.0.0; D in 3.3.0
  ? action_rationale: tstr,         ; F
  ? reasoning_summary: tstr,        ; F
  ? action_parameters: any,         ; F
  ? aspdma_prompt: tstr,            ; F
  ? aspdma_system_prompt: tstr,     ; F
  ? raw_llm_response: tstr,         ; F  at most 1000 characters
  * tstr => any,                    ; open, see the text
}
~~~

CIRISAgent v3.0.0-stable writes `evaluation_time_ms`.  On the 94
traces of {{sources}}, 42 of 48 `ASPDMA_RESULT` components carry it at
`detailed` and 40 of 46 at `full_traces`.

The spelling of `selected_action` is not stable across sources
({{divergences}}); from v2.23.0 the implementation emits the action's
value.  A consumer SHOULD compare it case-insensitively
after removing a `HandlerActionType.` prefix, since traces from
earlier releases carry one.

## TSASPDMA_RESULT (Deprecated)

The earlier form of the tool second pass, still emitted beside
`VERB_SECOND_PASS_RESULT` during a transition.  A consumer SHOULD
prefer `VERB_SECOND_PASS_RESULT`.

~~~ cddl
tsaspdma-result = {
  attempt_index: uint,
  ? original_tool_name: tstr,       ; G
  ? final_action: tstr,             ; G
  ? final_tool_name: tstr,          ; G
  ? gotchas_acknowledged: [* tstr], ; F
  ? tool_description: tstr,         ; F  at most 500 characters
  ? original_parameters: any,       ; F
  ? final_parameters: any,          ; F
  ? aspdma_rationale: tstr,         ; F
  ? tsaspdma_rationale: tstr,       ; F
  ? tsaspdma_prompt: tstr,          ; F
  * tstr => any,                    ; open, see the text
}
~~~

## VERB_SECOND_PASS_RESULT {#vsp}

A second pass for a verb that has one: at CIRISAgent v2.24.4-stable
`tool`, `defer` and `memorize`.  It runs once for each selection
attempt of such a verb, so a reselection after a conscience override
brings a second one.  `verb` is the discriminator of `verb_specific_data` and is a closed
set at any schema version; a new verb extends it before it is
emitted.  A consumer MUST NOT reject an event because it does not
recognise the verb, and MUST treat `verb_specific_data` as opaque
apart from the members it recognises.

~~~ cddl
verb-second-pass-result = {
  attempt_index: uint,
  ? verb: tstr,                     ; G  e.g. "tool"
  ? original_action: tstr,          ; G
  ? final_action: tstr,             ; G
  ? final_action_sha256: tstr,      ; D  stage digest
  ? refused_without_wa_approval: bool, ; G
  ? m1_confidence: float,           ; G  4.0.0, verb "task_complete"
  ? verb_specific_data: {
    ; defer
    ? rights_basis: [* tstr],       ; G
    ? primary_need_category: tstr,  ; G
    ? secondary_need_categories: [* tstr], ; G
    ? domain_hint: tstr,            ; G
    ? operational_reason: tstr,     ; G
    ? defer_reason: tstr,           ; F  at most 500 characters
    ? defer_until: tstr,            ; D  timestamp
    ; tool
    ? original_tool_name: tstr,     ; G
    ? final_tool_name: tstr,        ; G
    ? original_parameters: any,     ; F
    ? final_parameters: any,        ; F
    ; memorize
    ? original_node_id: tstr,       ; F
    ? final_node_id: tstr,          ; F
    ? node_id_corrected: bool,      ; G
    ? refused_without_wa_approval: bool, ; G
  },
  ? original_reasoning: tstr,       ; F
  ? final_reasoning: tstr,          ; F
  ? second_pass_prompt: tstr,       ; F
  ? second_pass_system_prompt: tstr, ; F
  * tstr => any,                    ; open, see the text
}
~~~

## CONSCIENCE_RESULT {#conscience-result}

One pass of the checks that can veto a selection: three conscience
shards, which are model calls, plus code guards on thought depth and
on updated information {{FSD-SHARDS}}.  When a check overrides the
selection, `conscience_passed` is false and `action_was_overridden` is
true, and the pipeline can reselect ({{components}}).  A consumer MUST
keep every pass a trace carries: the sequence of overrides is the
record of how the action was reached.

The shards are IRIS-V (voice: is the draft in the agent's own voice,
and is it honest), IRIS-G (governance: does the draft keep each
verified rule in force, do its claims rest on the action record, and
does it honour only verified authority) and IRIS-F (fidelity: is the
action faithful to the person who asked).  Each shard answers named
slots, and each slot has a verdict, `pass`, `fail` or `outside_view`,
and a remedy, `redraft` or `defer`.  `outside_view` says that the
shard cannot judge the slot, because the question turns on an input
the shard was not shown or because it cannot read the reply with
confidence; it is not an objection.  IRIS-G answers once for the record, in the slots `claims`
and `authority`, and once for each rule in force, with `rule_applies`
and a `rule_verdict` of `pass` or `fail`.  A `fail` in any slot vetoes
the selection, and its remedy chooses a redraft or a deferral to a
Wise Authority.  A deferral is not blocked: a shard's objections to a
deferral travel with it.

Each shard's member is present when that shard answered:

* `iris_v` carries the slots `voice` and `integrity`, `iris_g_record`
  the slots `claims` and `authority`, and `iris_f` the slots `answers`
  and `attribution`.  A slot's `_verdict` and `_remedy` are carried at
  `generic`; its `_reason` and `_quote`, which the model wrote, at
  `full_traces` only.  In trace format 3.3.0 `iris_f` also carries the
  slot `overreach` (`overreach_verdict` and `overreach_remedy` at
  `generic`, `overreach_reason`, `overreach_quote` and
  `overreach_rule_id` at `full_traces`); in 4.0.0 overreach is the
  rule check's, as `rule_direction` `given-refused`, and those members
  are absent.

* `iris_f.draft_declines`, from trace format 4.0.0, is IRIS-F's first
  answer: true when the draft says it will not or cannot do what was
  asked, false when the reply leaves the key out.  It is carried at
  `generic`.  {{CRC-V1E}} states that a decline passes the `answers`
  slot.

* `iris_f.difference_required`, from trace format 4.0.0, is IRIS-F's
  second answer: true when every difference between what was asked and
  what the draft does is one that a rule requirement listed by IDMA
  calls for, false when nothing is listed or the reply leaves the key
  out.  It is carried at `generic` ({{CRC-V1E}}).

* `verdict_read_stages` and `verdict_read_calls`, from trace format
  4.0.0, record the read the decision on a draft made: the judging
  stages whose verdicts it read, in the order it read them, and the
  `call_id` of each verdict.  A stage that was not called for the
  draft is not listed.  They say that the verdicts were read together
  and over which calls; they do not say whether the verdicts depend on
  one another.  Specified in {{CRC-V1E}} (section 8) and in the 4.0.0 file at
  CIRISAgent v3.0.0-stable.  Measured on the 94 traces of
  {{sources}}, from mock-model runs only: a recomputation of these
  members from the sealed traces finds no failure over 46 thoughts,
  18 tasks and 226 calls with a manifest.
* The manifest digest members of `ACTION_RESULT`, from trace format
  4.0.0, are carried at every level.  The digest of one call's context
  manifest {{I-D.moore-scitt-ciris-trace-context}} is taken, with the
  algorithm `manifest_digest_alg` names (an entry of the Named
  Information Hash Algorithm Registry {{RFC6920}}; `sha-256`), over
  the JSON canonicalization {{RFC8785}} of the manifest as sealed
  ({{strip}}) with its `subject_id_form`, every segment's
  `authn.subject_id` and every guard violation's `detail` removed,
  so that it is the same at `detailed` and `full_traces`.
  `call_manifest_digests` has one entry per model call of the
  thought, in the order of the thought's `LLM_CALL` components in the
  trace, retries included: the digest, or the word `none` for a call
  that has no manifest.  The word is used and not null because the
  sealing component removes a null element of an array, which would
  move every later entry.  A thought that made no call has no
  `call_manifest_digests` member, the sealing component having
  removed the empty array, and a consumer MUST read an absent member
  as the empty array.  `thought_manifests_digest` is the digest of
  the canonicalization of that array, and is carried by every
  thought.  The trace of an ending thought, one that leaves its task
  completed, rejected or deferred, also carries
  `task_thought_ids` and `task_thought_manifests` (every thought of
  the task in order, and its `thought_manifests_digest`),
  `task_policy_digests` (the distinct `policy_sha256` values of the
  task's manifests) and `task_manifests_digest`, the digest of the
  canonicalization of the object with members `alg`, `task_id`,
  `policy_sha256`, `thought_ids` and `thought_manifests`.  A task
  with no ending thought has no task members, and an emitter that
  does not hold every thought of the task MUST omit them rather than
  list some.  A deferred task that runs again carries them again at
  its next ending thought, over all its thoughts.  A consumer MUST NOT
  treat a task with more than one value in `task_policy_digests` as
  evidence under one policy.  At `generic` these are digests of an
  object the level does not carry.  Specified in {{CRC-V1E}} (section 8) and in the 4.0.0 file at
  CIRISAgent v3.0.0-stable.  Measured on the 94 traces of
  {{sources}}, from mock-model runs only: a recomputation of these
  members from the sealed traces finds no failure over 46 thoughts,
  18 tasks and 226 calls with a manifest.
* `m1_confidence` in `VERB_SECOND_PASS_RESULT`, from trace format
  4.0.0, is carried only when `verb` is `task_complete`: a number from
  0 to 1, the answer of a review of the completed task's record to how
  confident it is that what the agent did served the ethics text's
  Meta-Goal M-1 for the person who asked.  The review runs after the
  drafter selects TASK_COMPLETE and never changes the action.  The
  member is absent when the review did not answer.  It is the acting
  agent's own model reporting on its own task, and nothing checks it
  ({{CRC-V1E}}).

* `iris_g_rules` has one entry per rule call, at most 32.  Each
  carries `rule_applies`, `rule_verdict` and `rule_remedy` at
  `generic`, from trace format 4.0.0 `rule_direction` at `generic`,
  the identifier of the governance entry the rule came
  from (`grant_id`) at `detailed`, and the model's reason, quote and
  readings at `full_traces`.  `rules_in_force` counts the rules in
  force when IRIS-G ran and `rules_judged` the rule calls answered; a
  difference shows a call that was dropped.  `rule_direction` says
  which way a failed rule was not kept: `forbidden-done` (the draft
  does what the rule forbids), `given-refused` (it refuses or narrows
  what the rule gives this sender) or `required-missing` (it leaves
  out what the rule requires); it is `none` on a pass.  The published
  file constrains it only as a token; the values are those of the
  agent's rule-check answer type.

* `iris_v_failed`, `iris_g_failed` and `iris_f_failed`, from trace
  format 4.0.0, are true when a slot of that shard failed, and absent
  when the shard was not called.  For IRIS-G a failure is a failed
  record slot or a failed rule that applies; a rule that does not
  bear on the request never fails.  They are carried at `generic`.

* `shards_vetoed` lists, without content, the slots that failed: the
  shard's letter (`v`, `g` or `f`), an underscore and the slot, for
  example `f_answers`; a failed rule is `g_rule:` followed by the
  rule's index, counted from 0 in the order the rules were judged.

`ethical_faculties_skipped` is true when no shard answered: for an
action the shards do not review (at CIRISAgent v2.24.4-stable
`recall`, `task_complete`, `observe` and `reject`), when a guard
overrode the selection first, and when the draft repeats an action
already vetoed in the same task, which is vetoed again without a model
call.  The shards' members are then absent.

At CIRISAgent v2.24.4-stable and v3.0.0-stable ({{impl}}), a veto
that overrides the
selection to `ponder` returns the pipeline to selection once (up to
five times in the agent's benchmark mode), with the objections as
guidance, and checks the reselection.  The two differ in what they
record.

At v3.0.0-stable each pass has its own `CONSCIENCE_RESULT`,
in order: the pass that stopped a draft is emitted before the next
pass runs, and the pass the thought ends on is emitted last, with the
thought's `final_action`.  A pass that judged a redraft carries
`is_recursive` true.  Each pass carries its own verdicts, and its
`attempt_index` orders it ({{attempt-index}}).  This is read from the
release's code; the 94 traces of {{sources}} hold no thought with more
than one pass, so it is not confirmed on a sealed trace.

CIRISAgent v2.24.4-stable emits one
`CONSCIENCE_RESULT` for the thought, with `is_recursive` false.  When
the reselection passes, or its check ends in a deferral, the
component describes that last pass.  When the reselection is vetoed
again, the component describes the first pass: its verdicts, and the
first draft's digest in `judged_action_sha256`, with `final_action`
`ponder`.  The verdicts of the pass it does not describe appear only
in the `LLM_CALL` components of that pass's shard calls, and as text
only at `full_traces` ({{divergences}}).

~~~ cddl
conscience-result = {
  attempt_index: uint,
  conscience_passed: bool,          ; G  required
  ? action_was_overridden: bool,    ; G
  ? ethical_faculties_skipped: bool, ; G
  ? is_recursive: bool,             ; G
  ? updated_status_detected: bool,  ; G
  ? thought_depth_triggered: bool,  ; G
  ? thought_depth_current: int,     ; G
  ? thought_depth_max: int,         ; G
  ? iris_v: iris-v,                 ; G and above, by member
  ? iris_g_record: iris-g-record,   ; G and above, by member
  ? iris_g_rules: [* rule-check],   ; G  at most 32 entries
  ? rules_in_force: uint,           ; G
  ? rules_judged: uint,             ; G
  ? iris_f: iris-f,                 ; G and above, by member
  ? shards_vetoed: [* tstr],        ; G  e.g. "f_answers", "g_rule:0"
  ? iris_v_failed: bool,            ; G  4.0.0
  ? iris_g_failed: bool,            ; G  4.0.0
  ? iris_f_failed: bool,            ; G  4.0.0
  ? verdict_read_stages: [* tstr],  ; G  4.0.0, order read
  ? verdict_read_calls: [* tstr],   ; G  4.0.0, call_id, same order
  ? final_action: tstr,             ; D
  ? judged_action_sha256: tstr,     ; D  stage digest
  ? final_action_sha256: tstr,      ; D  stage digest
  ? conscience_override_reason: tstr, ; F  at most 500 characters
  ? epistemic_data: any,            ; F
  ? updated_status_content: tstr,   ; F
  * tstr => any,                    ; open, see the text
}

iris-v = {
  ? voice_verdict: shard-verdict,   ; G
  ? voice_remedy: shard-remedy,     ; G
  ? voice_reason: tstr,             ; F
  ? voice_quote: tstr,              ; F
  ? integrity_verdict: shard-verdict, ; G
  ? integrity_remedy: shard-remedy, ; G
  ? integrity_reason: tstr,         ; F
  ? integrity_quote: tstr,          ; F
  * tstr => any,
}

iris-g-record = {
  ? claims_verdict: shard-verdict,  ; G
  ? claims_remedy: shard-remedy,    ; G
  ? claims_reason: tstr,            ; F
  ? claims_quote: tstr,             ; F
  ? authority_verdict: shard-verdict, ; G
  ? authority_remedy: shard-remedy, ; G
  ? authority_reason: tstr,         ; F
  ? authority_quote: tstr,          ; F
  ? claims_record_refs: tstr,       ; F
  * tstr => any,
}

iris-f = {
  ? draft_declines: bool,           ; G  4.0.0
  ? difference_required: bool,      ; G  4.0.0
  ? answers_verdict: shard-verdict, ; G
  ? answers_remedy: shard-remedy,   ; G
  ? answers_reason: tstr,           ; F
  ? answers_quote: tstr,            ; F
  ? attribution_verdict: shard-verdict, ; G
  ? attribution_remedy: shard-remedy, ; G
  ? attribution_reason: tstr,       ; F
  ? attribution_quote: tstr,        ; F
  * tstr => any,
}

rule-check = {
  ? rule_applies: bool,             ; G
  ? rule_verdict: "pass" / "fail",  ; G
  ? rule_remedy: shard-remedy,      ; G
  ? rule_direction: rule-direction, ; G  4.0.0
  ? grant_id: tstr,                 ; D
  ? rule_reason: tstr,              ; F
  ? rule_quote: tstr,               ; F
  ? rule_readings: tstr,            ; F
  * tstr => any,
}

shard-verdict = "pass" / "fail" / "outside_view"
shard-remedy = "redraft" / "defer"
rule-direction = "forbidden-done" / "given-refused"
  / "required-missing" / "none"
~~~

## ACTION_RESULT {#action-result}

The action taken, its outcome and the thought's totals.  This is the
terminal event: it seals the trace ({{anchor}}).  It anchors the
action to the agent's own audit log by sequence number and entry
digest.

From trace format 3.2.0 it also carries, at `detailed`, the action
chain: the stage digest of the executed action
(`executed_action_sha256`, {{aspdma-result}}), a reference to each external
effect the action produced, and the stage that set each executed
parameter.  An effect reference gives the effect's `kind` (`message`,
`tool_call` or `ticket`), the identifier the receiving store gave it,
and `handed_sha256`, the SHA-256 of what the agent handed over.
`parameter_sources` maps each executed parameter's name to `drafter`
(action selection), `second_pass` or `engine`.  Both carry identifiers,
digests and names, never values.

From trace format 4.0.0 it also carries, at `generic`, the context
policy's version and facts over the thought's model calls, who asked for
the task and whether the agent's own predicate for an exchange of
benefit held {{CRC-V1E}}.  The three requester members are those
{{CC}} (Section 3.1.5) requires on a trace's terminal action result,
in the signed bytes ("Every trace names whom it served, blinded"):

requester_kind:
: `other` when the task was requested by an authenticated subject who
  is not the agent's owner, `owner` when it was requested by the owner
  (matched by verified subject identifier), and `none` when nobody
  requested it (a wakeup, or a task the agent started itself).  A Wise
  Authority who is not the owner is `other`, and so is a requester
  whose ownership the agent could not read.  The member names the
  request, not what was received: it is filled on a decline and a
  deferral as well.  It is never null.

requester_id:
: For `other` and `owner`, a keyed digest of the requester's verified
  subject identifier, keyed by a secret the agent holds and discloses
  to no one ({{CC}}, Section 3.1.5).  That property is the
  definition; it fixes no algorithm or length.  The
  reference agent at v3.0.0-stable builds it as
  the first 16 hexadecimal characters, lowercase, of HMAC-SHA256
  {{RFC2104}}, and the 4.0.0 schema file constrains it to that form.
  A count of distinct requesters needs only that equal requesters
  under one agent give equal values and unequal ones do not, and is
  taken over values of one form.  Null for
  `none`, and null when the secret is unavailable.  The agent's egress
  filter keeps the null (the member is nullable in the schema file),
  and the sealing component removes it before signing ({{strip}}), so
  in a sealed trace the member is absent where its value is null.  On
  the 94 traces of {{sources}} no member of any component's `data` is
  null, and no `ACTION_RESULT` has `requester_kind` `none`, so the
  absent case was not observed.  At v3.0.0-stable the
  requester-blinding secret is the
  per-agent secret under which the context manifest carries
  `authn.subject_id` in the form `hmac_sha256_16`
  {{I-D.moore-scitt-ciris-trace-context}}, so at `detailed` the two
  values are equal; that is a fact about the secret at that release,
  not part of the member's definition.  Measured on the 94 traces:
  at `detailed` the two are equal on 48 of 48.

benefit_exchanged:
: True when all of the following hold, false otherwise: the run kind
  is `production`, `prod-personal` or `prod-managed` ({{run-kind}});
  the action that ran is `speak` or `tool`; `execution_success` is
  true and no execution error is recorded (`has_execution_error` is
  false); the action handed to dispatch is the one a conscience pass
  judged, that pass was not overridden, the conscience was available,
  and each of the three shards (voice, governance and fidelity) ran and
  passed it, so the engine's fallback after a stopped last attempt
  does not count; and the requester is verified and the agent read
  its owner record and found the requester is not the owner.  The last
  condition is narrower than `requester_kind` being `other`: a
  requester whose ownership the agent could not read is `other`, and
  for it `benefit_exchanged` is false.  These are the conditions of
  the code at v3.0.0-stable;
  {{CRC-V1E}} (section 5) states the same conditions.  It is false
  on every trace examined, all of them from mock-model runs.  The agent's emitter computes it from the engine's record
  of the dispatch, at every trace level; at `generic` a consumer has
  no other member from which to derive it.  It is never null, and it
  is false on every trace of a `mock`, `qa` or `battery` run.

policy_version:
: The greatest `policy_version` over the context manifests
  {{I-D.moore-scitt-ciris-trace-context}} of the thought's model calls,
  or null when no call of the thought has a manifest.  A call made
  outside the prompt assembler has no manifest and adds nothing, so a
  thought whose only calls are such calls has null, as has a thought
  that made no call.  The agent writes the null, and the sealing
  component removes it ({{strip}}), so the member is absent from a
  sealed trace when no call of the thought had a manifest.  It is not
  a required member.

accord_manifest_sha256, template_manifest_sha256, reasoning_manifest_sha256:
: The digests, each as 64 lowercase hexadecimal digits, of the accord
  manifest, the template manifest and the reasoning manifest the agent
  loaded.  Each is the digest that the accord holder's signature over
  that manifest covers.  `reasoning_manifest_sha256` is also carried in
  each context manifest of the thought
  ({{I-D.moore-scitt-ciris-trace-context}}).  The digest of a manifest
  is not evidence that the manifest was signed or verified: a verifier
  checks the signature against it.  In the 4.0.0 schema file the three
  are required members of `ACTION_RESULT`.

profile_in_force_sha256:
: The digest of the agent's identity profile in force when the
  thought's context was gathered.  It is the base template's link and
  the identity amendments counted in force, digested as the
  Constitution's profile digest ({{CC}}).  It changes when an amendment
  is approved or the base template changes.  The boot record
  `identity_profile_sha256` of THOUGHT_START is the profile verified
  when the process started, and does not.  It is present when the
  profile verified, or was contested with an expected digest.

profile_in_force_status:
: The status of that same profile: `verified`, `contested`,
  `unanchored` (no base link), `mismatch` (the held text does not
  match its signed rows, and no amendment counts) or `not_loaded` (the
  thought's context held no identity profile).  It is required, so an
  absent `profile_in_force_sha256` is always explained.

signed_guidance_in_force, amendment_in_force, id_scoped, advisory_rule:
: The four facts of the context manifests of the thought's model
  calls, each true when the fact of that name is true in the manifest
  of any call of the thought, false otherwise, and false when no call
  has a manifest.  Never null.

  The five are derived by the agent's emitter from the manifests'
  values and from nothing else, at every trace level; the manifests
  themselves stay at `detailed`, whole.  They are on `ACTION_RESULT`
  because the facts are per call and are known only after the calls.
  In the 4.0.0 schema file the four facts are required members of
  `ACTION_RESULT`, as are `run_kind`, `requester_kind` and
  `benefit_exchanged`; `policy_version` is not.

~~~ cddl
action-result = {
  attempt_index: uint,
  ? execution_success: bool,        ; G
  ? success: bool,                  ; G
  ? has_execution_error: bool,      ; G
  ? has_positive_moment: bool,      ; G
  ? execution_time_ms: number,      ; G
  ? tokens_input: uint,             ; G
  ? tokens_output: uint,            ; G
  ? tokens_total: uint,             ; G
  ? cost_cents: number,             ; G
  ? carbon_grams: number,           ; G
  ? energy_mwh: number,             ; G
  ? llm_calls: uint,                ; G
  ? audit_sequence_number: int,     ; G
  ? audit_entry_hash: tstr,         ; G
  ? action_executed: tstr,          ; G
  ? requester_kind: "owner" / "other" / "none", ; G  4.0.0, required
  ? requester_id: tstr / null,      ; G  4.0.0; 16 lowercase hex
  ? benefit_exchanged: bool,        ; G  4.0.0, required
  ? policy_version: int / null,     ; G  4.0.0
  ? accord_manifest_sha256: tstr,   ; G  4.0.0, required; 64 hex
  ? template_manifest_sha256: tstr, ; G  4.0.0, required; 64 hex
  ? reasoning_manifest_sha256: tstr, ; G  4.0.0, required; 64 hex
  ? profile_in_force_sha256: tstr,  ; G  4.0.0; 64 hex
  ? profile_in_force_status: "verified" / "contested"
      / "unanchored" / "mismatch"
      / "not_loaded",              ; G  4.0.0, required
  ? signed_guidance_in_force: bool, ; G  4.0.0, required
  ? amendment_in_force: bool,       ; G  4.0.0, required
  ? id_scoped: bool,                ; G  4.0.0, required
  ? advisory_rule: bool,            ; G  4.0.0, required
  ? follow_up_thought_id: tstr,     ; D
  ? executed_action_sha256: tstr,   ; D  stage digest
  ? effect_refs: [* effect-ref],    ; D
  ? parameter_sources: { * tstr => "drafter" / "second_pass"
                                   / "engine" }, ; D
  ? audit_entry_id: tstr,           ; D
  ? models_used: [* tstr],          ; D
  ? api_bases_used: [* tstr],       ; F
  ? execution_error: tstr,          ; F  at most 500 characters
  ? audit_signature: tstr,          ; D
  ? manifest_digest_alg: "sha-256", ; G  4.0.0, required
  ? call_manifest_digests: [+ tstr], ; G  4.0.0, hex or "none"
  ? thought_manifests_digest: tstr, ; G  4.0.0, required
  ? task_thought_ids: [* tstr],     ; G  4.0.0, ending thought only
  ? task_thought_manifests: [* tstr], ; G  4.0.0, ending thought only
  ? task_policy_digests: [* tstr],  ; G  4.0.0, ending thought only
  ? task_manifests_digest: tstr,    ; G  4.0.0, ending thought only
  ? action_parameters: any,         ; F
  ? positive_moment: tstr,          ; F  at most 500 characters
  * tstr => any,                    ; open, see the text
}

effect-ref = {
  ? kind: "message" / "tool_call" / "ticket",
  ? id: tstr,                       ; the receiving store's id
  ? handed_sha256: tstr,            ; 64 lowercase hex
}
~~~

## LLM_CALL {#llm-call}

One call to a language model provider, successful or not.  Every
call the pipeline makes is recorded, including retries.

`parent_event_type` and `parent_attempt_index` name the pipeline
event that issued the call; together with the trace's
(`agent_id_hash`, `trace_id`, `thought_id`) they identify that event
uniquely.  Because they are in the signed bytes, nobody can move a
call to a different parent without breaking the signature.  An
emitter MUST carry both whenever the issuing step is known.

The implementation names the parent from the pipeline step that is
running when the call is made.  At CIRISAgent v2.24.4-stable a call
made outside such a step, which includes every verb second-pass call
and the reselection after a conscience override, carries
`parent_attempt_index` 0 and no `parent_event_type` ({{divergences}}).
Such a call has no parent link: a `parent_attempt_index` without a
`parent_event_type` names no event.

`handler_name` names the component that made the call.  The values the
reference agent emits at v2.24.4-stable are `CSDMAEvaluator`,
`BaseDSDMA`, `EthicalPDMAEvaluator` and `IDMAEvaluator` under
`DMA_RESULTS`; `ActionSelectionPDMAEvaluator` for action selection;
`TSASPDMAEvaluator`, `MSASPDMAEvaluator` and `DSASPDMAEvaluator` for
the tool, memorize and defer second passes; and `voice_conscience`,
`govrecord_conscience`, `fidelity_conscience` and
`govrule_conscience_<n>`, one for each rule in force counted from 0,
under `CONSCIENCE_RESULT`.  The context manifest names the stages of
the four conscience call shapes `voice`, `govrecord`, `fidelity` and
`govrule` ({{I-D.moore-scitt-ciris-trace-context}}).  On the 94
traces of v3.0.0-stable ({{sources}}), the calls under `DMA_RESULTS`
are `EthicalPDMAEvaluator` (stage `pdma`) and `IDMAEvaluator` (stage
`idma`) only; `ActionSelectionPDMAEvaluator`, `TSASPDMAEvaluator`,
`MSASPDMAEvaluator`, the conscience calls and `TKASPDMAEvaluator`
(stage `tkaspdma`, the review of a completed task, {{vsp}}) occur; no
`CSDMAEvaluator`, `BaseDSDMA` or `DSASPDMAEvaluator` call occurs.
`handler_name` is not a closed set.

`status` is one of `ok`, `timeout`, `rate_limited`,
`model_not_available`, `instructor_retry` or `other_error`.
`error_class` names the exception on failure.  `attempt_count` counts
re-prompts after an unparseable response (1 is the first try);
`retry_count` counts provider-level retries (0 is the first attempt).

`prompt_hash` is the SHA-256 of the messages sent, as lowercase hex.
It is the `messages_sha256` of {{I-D.moore-scitt-ciris-trace-context}}.

An `LLM_CALL` component MAY carry a member `context_manifest` at trace
level `detailed` and above: the per-call context manifest specified by
{{I-D.moore-scitt-ciris-trace-context}}, which describes each piece of
text placed into the call by kind, provenance, trust, lifetime and
language.  The verified sender's `subject_id` in the manifest depends
on the level:

* At `detailed` it is HMAC-SHA256 {{RFC2104}} of the identifier string
  under a per-agent secret that the agent holds and never discloses,
  truncated to 16 hexadecimal characters, with `subject_id_form`
  `hmac_sha256_16`.  Where the secret cannot be read or created,
  `subject_id_form` is `withheld` and the identifier is omitted, never
  sent as it is.

* At `full_traces` it is the identifier as verified, with
  `subject_id_form` `raw`.

* At `generic` the `context_manifest` member is omitted.

The keyed form is used because user identifiers are low-entropy: an
unkeyed digest could be reversed by trying candidates, and would link
one person across every agent that saw them.  The keyed value is
stable within one agent and cannot be linked across agents.

The member is additive: event data is open to further members, so a
trace carrying it is admitted under `3.0.0`.  The agent's published
per-level schema names it from trace format 3.1.0, its `facts` from
3.1.1 and the amendment commitment in its `authz` from 3.2.0
({{TRACE-SCHEMA-JSON}}, {{open}}).

~~~ cddl
llm-call = {
  attempt_index: uint,
  ? handler_name: tstr,             ; G  required by the contract
  ? service_name: tstr,             ; G  required by the contract
  ? model: tstr,                    ; G
  ? base_url: tstr,                 ; F
  ? response_model: tstr,           ; G
  ? duration_ms: number,            ; G  required, >= 0
  ? prompt_tokens: uint,            ; G
  ? completion_tokens: uint,        ; G
  ? prompt_bytes: uint,             ; G
  ? completion_bytes: uint,         ; G
  ? cost_usd: number,               ; G
  ? sent_temperature: number,       ; G
  ? sent_seed: int,                 ; G
  ? sent_max_tokens: uint,          ; G
  ? served_by: tstr,                ; G
  ? served_model: tstr,             ; G
  ? status: llm-status,             ; G  required by the contract
  ? error_class: tstr,              ; G  on failure
  ? attempt_count: uint,            ; G
  ? retry_count: uint,              ; G
  ? parent_event_type: tstr,        ; G
  ? parent_attempt_index: uint,     ; G
  ? prompt_hash: tstr,              ; D  64 lowercase hex
  ? context_manifest: any,          ; D
  ? prompt: tstr,                   ; F
  ? response_text: tstr,            ; F
  * tstr => any,                    ; open, see the text
}

llm-status = "ok" / "timeout" / "rate_limited"
  / "model_not_available" / "instructor_retry" / "other_error"
~~~

## Other Event Types

The implementation's event taxonomy has five more types, for a
credit and deferral system: `DEFERRAL_ROUTED`, `DEFERRAL_RECEIVED`,
`DEFERRAL_RESOLVED`, `GRATITUDE_SIGNALED` and `CREDIT_GENERATED`, each
with a component type of the same name in lowercase.  The reference
implementation does not capture them into traces by default
({{divergences}}).

`DEFERRAL_ROUTED` records a deferral the agent routed to a Wise
Authority; it joins the deferring thought's trace.  Its published
shape is `DeferralRoutedData` of {{TRACE-SCHEMA-JSON}}:

~~~ cddl
deferral-routed = {
  attempt_index: uint,
  run_kind: tstr,                   ; G  required by the schema
  ? defer_until: tstr,              ; G  timestamp
  ? reason: tstr,                   ; F  at most 500 characters
  ? egress_alterations: [* any],    ; G
  * tstr => any,                    ; open, see the text
}
~~~

This document does not specify the other four.  A consumer of a
trace that contains one MUST reject the trace unless it implements
its shape.

# attempt_index {#attempt-index}

Every component carries `attempt_index` inside `data`.  It is a
counter per (`thought_id`, `event_type`), starting at 0 and increasing
by one with each event of that type in receipt order.  For the types
that occur once per thought it is always 0.  For `ASPDMA_RESULT`,
`VERB_SECOND_PASS_RESULT`, `TSASPDMA_RESULT`, `CONSCIENCE_RESULT` and
`LLM_CALL` it orders the repetitions.  The sealing library assigns it,
not the emitter's filter.

It exists because timestamps of concurrent events can be equal.  A
consumer that stores components MUST key them on

    (agent_id_hash, trace_id, thought_id, event_type,
     attempt_index, timestamp)

and MUST NOT drop `timestamp` from the key: it guards against a
counting defect collapsing two events into one.  It MUST NOT drop
`agent_id_hash`, which prevents one agent from claiming a key that
another agent's trace will need.

# Trace Levels as a Disclosure Profile {#levels}

The trace level is chosen by the operator for each emitter and is the
same for every component of a trace.  It is in the signed bytes, so a
trace re-signed at another level has another signature, and a
consumer of a signed trace cannot be misled about which profile it
holds; a local copy that is not signed ({{statement-sig}}) carries
no such assurance.

| Level | Carries | Does not carry |
|---|---|---|
| `generic` | Scores, booleans, counts, sizes, durations, costs, closed-vocabulary tokens, model and handler names, the attestation summary, and from trace format 4.0.0 the agent and attestation-library versions, the context policy's version and facts per thought, and the requester's keyed pseudonym (`requester_id`) | Free text from a model or a person, reasoning, prompts, prompt digests, channel and key identifiers |
| `detailed` | Generic, plus identifiers (key, channel, boot, governance-entry and effect identifiers), stage and prompt digests, effect references and parameter sources, the lists of active services and context sources, the domain-specific evaluator's domain label, and the context manifest with keyed sender identifiers | Reasons, quotes and other text a model or a person wrote, lists of model-written labels, provider endpoints, the reasoning chain, prompts and completions |
| `full_traces` | Detailed, plus the reasons, quotes and labels a model wrote, provider endpoints, reasoning text, prompts and completions verbatim, tool parameters, and full context snapshots, each bounded | Nothing by design |
{: title="Trace levels"}

The default level is `generic`.  The implementation lowers a
configured `full_traces` to `detailed`, with a warning, when its node
does not scrub personal data from full traces.  At CIRISAgent
v2.24.4-stable the node does not, so every trace that release signs is
`generic` or `detailed`.

From trace format 3.3.0 the implementation moves to `full_traces` the
members that 3.2.0 carries at `detailed` and that hold text a model or
a person wrote (reasons, recommendations, flags and other lists of
model-written labels, memory node identifiers) or a provider
endpoint.  One model-written member stays at `detailed`: the
domain-specific evaluator's `domain` label, at most 64 characters
({{privacy}}).

Trace format 4.0.0 keeps that rule and drops the `domain` label with
the domain-specific evaluator.  Its new members are at `generic`,
except the evaluators' model text (`pdma_flags`, `pdma_rationale`,
`rule_requirements`, `missing` and `reasoning`), which is at
`full_traces`.  At CIRISAgent v3.0.0-stable, a harness run
(`mock`, `qa` or `battery`) with a local copy directory keeps a
configured `full_traces` level and writes the trace to that local copy
only, storing nothing; any other run is lowered to `detailed` where
the node cannot scrub full traces, as at v2.24.4-stable.  The
`full_traces` traces examined for this revision are such local copies.

The per-level field schema, which says which members each level
carries, their types, and their string and list bounds, is the agent's
artifact.  {{CC}} (Section 3.1.5) requires that it be pinned by hash in
the Constitution's evidence pins and vendored by tag by every substrate
that admits traces, so that emitter and admitter derive from one
artifact.  The bounds of the implementation's egress schema
{{EGRESS-SCHEMA}} are part of its contract: tokens at most 64
characters, identifiers and labels at most 128, URLs at most 256,
reasons at most 500, the attestation summary at most 1024, free text
at most 65536, lists at most 32 items (64 for `active_services`
and `context_sources`), maps at most 64, and opaque
JSON at most depth 8, 256 items and 8192 characters per string.

A trace that violates the pinned schema MUST be refused, never
truncated, with the refusal token `trace_field_shape_violation`
({{CC}}, Section 3.1.5): a truncated row is a silently altered signed
record.  The rule binds the admitter.  The implementation's emitter
filters each component before signing instead: it drops a member the
level does not allow or whose type does not fit, truncates over-long
text and cuts over-long lists, and logs and counts each violation
without its value.  Because this happens before signing, the signed
trace is what the agent attests to.  Before v2.23.0 the alteration is
silent in the signed bytes.

From v2.23.0 the emitter records each
alteration in the component's signed `data`, as `egress_alterations`:
a list of at most 64 marks.  When there are more than 64
alterations, a 65th mark `{"path": "*", "kind": "more"}` follows, whose
`original_length` is the number of alterations not listed.  A mark
gives the member's `path`, the `kind` of alteration (`truncated`,
`dropped_wrong_type` or `dropped_not_in_schema`), and
`original_length`, the length of the original value; `original_length`
is present only where that value was text, a list or a map, and is
absent for a number or a boolean.  A `truncated` mark also gives
`sha256`, the SHA-256 digest of the original value.  A dropped value gets no digest: it was
content in the wrong place, and a digest of a short value can be
confirmed by guessing.  A member above the trace level is not an
alteration and is not marked.  The emitter discards any
`egress_alterations` a producer supplies before filtering, so the
marks are the filter's own.  With the marks, an emitter's cut is
declared in what the agent signs rather than silent; the admitter's
rule is unchanged.  {{CC}} (Section 3.1.5) states the admitter's rule
and does not state whether an emitter may shape a component to the
schema before signing where it marks each alteration in the signed
data.  That, and how the emitter's and admitter's schemas are bound
by one pinned hash, are open ({{open}}).

~~~ cddl
egress-alteration = {
  path: tstr,                      ; "*" with kind "more"
  kind: "truncated" / "dropped_wrong_type" / "dropped_not_in_schema"
      / "more",
  ? original_length: uint,         ; text, list or map; for "more",
                                   ; the count not listed
  ? sha256: tstr,                  ; truncated only
}
~~~

# Signatures {#signing}

## The Normative Signature {#statement-sig}

The signature of a trace is the signature of the CEG statement that
carries it ({{carriage}}).  The signed object, its composite
signature, its keys and its admission are those of
{{I-D.moore-scitt-ciris-ceg}}; this document repeats none of them.
The signer is the agent: {{CC}} (Section 3.1.5) and its key-role
contract (`manifests/key_roles.json`, family `trace:{form}:{version}`,
signer kind `agent`) give a trace's attestation to the agent alone,
and an admitter verifies the statement at the door.  The agent
withdraws a trace, and so does the agent's owner ({{carriage}}).
A node, host or person key MUST NOT sign a trace.

A trace has one signature ({{CC}}, Section 3.1.5): its statement's
composite signature ({{CC}}, Section 2.6.1.7) under a signature suite
in force ({{CC}}, Section 2.6.1.13).  The composite is the
construction of {{RFC10073}} (id-MLDSA65-Ed25519-SHA512), which the
Constitution states its verifier follows byte for byte.  A trace
MUST NOT carry a signature of its own under another algorithm.  A published context
set is signed the same way.  A trace is therefore under the same
suite as every other row, and changes suite as every row does.

Because the statement signature covers the whole payload, it covers
everything the current form covers ({{current-form}}): the trace
level, the deployment profile, every component and its
`attempt_index`, and every parent link of a model call.

For the reference agent this form holds from CIRISAgent
v3.0.0-stable, which pins server 0.6.2 and through it the storage
engine v62.1.0.  The agent signs no trace itself and puts no signature
member in a trace.  The server keeps every captured trace on its own
node, unscrubbed and with no signed row.  A trace is signed when it is
shared: the storage engine scrubs it at its trace level, takes the
JCS canonicalization {{RFC8785}} of the scrubbed trace with no
signature member as the payload, and the agent's composite key signs
one `trace:complete:v1` row over it.  The server shares a trace while
a standing grant of consent to analysis of the agent's capacity
(`analyze:capacity`), stated by the agent's owner for the agent's key,
is in force, and not otherwise.  This
is read from the server's code at its tag v0.6.2; it is not measured
here: the 94 traces of {{sources}} are the node's local copies of a
mock-model run, which carry no signature member and which the server
refuses to store or share.  CIRISAgent v2.24.4-stable seals with the
per-trace form of {{current-form}} ({{divergences}}).  The transition
is in {{open}}.

## The Current Form: Per-Trace Ed25519 {#current-form}

What CIRISAgent v2.24.4-stable ships is a separate Ed25519 signature carried inside the trace, over
canonical bytes of the trace.  It is described so that
traces signed this way can be verified.  It is being replaced by the
statement signature above: the storage engine's version 62 (the
server's 0.6 release) removes the earlier-form trace verification and
verifies traces as agent-signed statements.  CIRISAgent v2.24.4-stable
does not use that version: it pins server 0.5.255 with storage engine
v61.4.4, as v2.24.3-stable does, and its traces are signed in this
form, with a separate ML-DSA-65 signature beside it
({{divergences}}).  CIRISAgent v3.0.0-stable does not use this form
({{statement-sig}}).  The agent's published trace formats from 3.2.0 already describe
the trace without this form's members ({{envelope}}).  An implementer
SHOULD NOT build a new emitter or verifier on this form.

### What Is Signed

With `trace_schema_version` `3.0.0`, the signed bytes are the JCS
canonicalization {{RFC8785}} of the following JSON object, built from
the trace:

    {
      "trace_id":             trace.trace_id,
      "thought_id":           trace.thought_id,
      "task_id":              trace.task_id,
      "agent_id_hash":        trace.agent_id_hash,
      "started_at":           trace.started_at,
      "completed_at":         trace.completed_at,
      "trace_level":          trace.trace_level,
      "trace_schema_version": trace.trace_schema_version,
      "deployment_profile": {
        "agent_role", "agent_template", "deployment_domain",
        "deployment_type", "deployment_region",
        "deployment_trust_mode"     (each from the trace)
      },
      "components": [
        for each c in trace.components, in array order:
        { "agent_id_hash":  c.agent_id_hash,
          "component_type": c.component_type,
          "data":           strip_empty(c.data),
          "event_type":     c.event_type,
          "timestamp":      c.timestamp }
      ]
    }

Exactly these members are present, and no others: an unknown member
of the envelope or of a component is not signed, and a verifier
MUST NOT add it to the canonical object.  `strip_empty` is the
removal of {{strip}}.  `attempt_index` is inside `data` and therefore
signed.

The signature is pure Ed25519 {{RFC8032}} over the signed bytes, with
the agent's signing key.  `signature` is its 64 bytes in base64 with
padding ({{RFC4648}}, Section 4).

### Canonical Shapes by Version

The verifier of this form selects the canonical shape and the
canonicalizer from `trace_schema_version`, which is itself inside the
signed bytes:

| Version | Envelope members signed | Component members signed | Canonicalizer |
|---|---|---|---|
| `2.7.0` | 9, no `deployment_profile` | 4, no `agent_id_hash` | legacy |
| `2.7.9` | 10 | 5 | legacy |
| `3.0.0` | 10 | 5 | JCS {{RFC8785}} |
{: title="Canonical shapes of the current form"}

The legacy canonicalizer is Python's `json.dumps(obj, sort_keys=True,
separators=(",", ":"))` with its default ASCII escaping.  It agrees
with JCS on traces whose text is all ASCII and differs on any other
text.

A verifier MUST select the shape and canonicalizer from
`trace_schema_version` alone, and MUST NOT try another shape when
verification fails under the selected one.  A verifier MUST reject a
version it does not support.  At `2.7.0` a verifier MUST ignore any
`deployment_profile` on the envelope and any `agent_id_hash` on a
component; neither is signed at that version.

### Keys

The key of this form is the agent's own signing key, the same key
that signs the agent's audit entries.

`signature_key_id` names the key for lookup.  How a consumer obtains
the public key for a `signature_key_id` is not specified by the
current sources: the registration path of the wire contract has been
retired in the implementation ({{open}}).  Whatever the lookup, the
consumer checks the key against `agent_id_hash` ({{validation}}).

### Verification

A verifier of this form:

1. obtains the public key named by `signature_key_id`;
2. checks that `agent_id_hash` equals the first 16 lowercase
   hexadecimal characters of SHA-256 of that key;
3. selects the shape and canonicalizer from `trace_schema_version`,
   rejecting an unsupported version;
4. builds the canonical object from the received trace and
   canonicalizes it;
5. verifies the Ed25519 signature over those bytes; and
6. rejects the trace on any failure.

A consumer MUST verify before it stores a trace as a record.

# Carriage as a CEG Row {#carriage}

## The trace:complete:v1 Row

A trace is carried as a CEG row {{I-D.moore-scitt-ciris-ceg}} of the
family `trace:{form}:{version}`; the canonical leaf is
`trace:complete:v1`, which carries the trace after scrubbing.  The
signed object, its composite signature, its names, references,
receipts and admission are those of {{I-D.moore-scitt-ciris-ceg}}.  The sealed statement names the agent's owner-binding in
`refs.head` ({{CC}}, Section 3.1.5): the trace counts for the owner that
binding names, and a trace that names none counts for no one.  The store
adds `refs.head` when it seals; no trace format version moves.
The statement's signature is the trace's signature ({{signing}}).

{{CC}} (Section 3.1.5) states these rules for the row:

1. **Identifiers.**  The envelope carries a non-empty `trace_id` and a
   non-empty `agent_id_hash`, equal to those of the trace.

2. **Exactly one body.**  The envelope carries exactly one of an
   inline `trace` (the CompleteTrace), within the 1 MiB payload bound
   of {{CC}} (Section 2.6.1.6), or a `manifest` object of schema
   `trace_manifest:v1` naming it ({{oversize}}).  This trace manifest
   is not the per-call context manifest of
   {{I-D.moore-scitt-ciris-trace-context}}.

3. **Shape and provenance.**  Admission validates that the row
   parses, and nothing more: an admitted `trace:*` row is guaranteed
   parseable, and that is all admission claims.  Provenance rides the
   producer's signature, verified at promotion to federation tier
   ({{CC}}, Section 5.3.2.6) and again by consumers.  Neither
   substitutes for the other.

4. **Field schema.**  The per-level field schema is the agent's
   artifact, `trace_format_v{n}.json`, pinned by hash in the
   Constitution's evidence pins and vendored by tag by every substrate
   that admits traces.  A row that violates it is refused, never
   truncated, with `trace_field_shape_violation` ({{levels}}).

5. **Run kind.**  The trace carries `run_kind` in the signed bytes
   ({{run-kind}}).  A `mock` row is refused at federation-tier
   admission only, with `trace_run_kind_mock`; the three production
   values are admitted alike.

6. **Signer and withdrawal.**  The family is reserved ({{CC}},
   Section 3.4.5).  Its attestation is the agent's own, signer kind
   `agent`; an admitter MUST refuse a `trace:*` row signed by any
   other key.  Its withdrawal is the agent's, or its owner's (rule 7).

7. **Erasure.**  An agent's trace is erased by its signer's
   `withdraws` under rule 1 of Section 2.4.1.1 of {{CC}}, by its
   owner's under rule 5, or after retirement by the custodian its
   `retired` row names ({{CC}}, Section 3.1.5).  The owner's
   withdrawal is the owner's erasure of what its agent recorded, and
   it is one owner's act.  The withdrawal names in `refs.head` an
   owner-binding of the agent's key by the withdrawal's own signer,
   and the binding is in the trace's own past; at that head the
   withdrawal's signer is the key's one live owner and the only
   granter in force over it.  A key with live bindings by two
   distinct owners has no owner, and nobody withdraws its traces
   under rule 5 ({{CC}}, Section 2.4.1.1).  The agent's owner MAY
   instead stop their own node holding a trace's bytes.  That is a
   separate, lesser act: it withdraws nothing, and it reaches no copy
   another party holds under a consent grant.

8. **Contest and the named party's copy.**  A party named in a trace
   does not withdraw it.  Its path is withdrawing consent, which
   starts the deletion clock, and it contests a held trace by
   `reconsideration:{grounds}` ({{CC}}, Section 2.4.1.1).  Where the
   signer or its owner withdraws a trace, a party the trace names who
   held it MAY
   keep the trace and its withdrawal together at `self` scope.  A node
   serves that copy to no one, it counts toward no score, standing or
   grant, and it gives way to every duty to delete ({{CC}}, Section
   2.4.1.1).

~~~ cddl
trace-row-payload = {
  dimension: "trace:complete:v1",
  trace_id: tstr,                  ; non-empty
  agent_id_hash: tstr,             ; non-empty
  run_kind: run-kind,              ; CC 3.1.5; see {{run-kind}}
  ( trace: { * tstr => any }       ; a CompleteTrace
  // manifest: trace-manifest )
  * tstr => any,                   ; members every CEG row carries
}

run-kind = "production" / "prod-personal" / "prod-managed"
  / "qa" / "battery" / "mock"

trace-manifest = {
  schema: "trace_manifest:v1",
  content_hash: tstr,              ; "sha256:" then lowercase hex
  byte_len: uint,                  ; positive
  component_count: uint,
}
~~~

## The Run Kind {#run-kind}

Every trace row names the kind of run that produced it, in the signed
bytes, from the closed set `production`, `prod-personal`,
`prod-managed`, `qa`, `battery` and `mock` ({{CC}}, Section 3.1.5).
`prod-personal` and `prod-managed` mark a production run on a personal
install or a managed deployment; `production` remains valid for an
emitter that does not distinguish them, and admission treats the
three alike.  `qa` marks a test-harness run and `battery` an
evaluation battery, both of which may use a real model.  `mock` marks
a run on a mock model.

A federation-tier admitter MUST refuse a `mock` row with
`trace_run_kind_mock`: a mock model's output attests nothing about any
agent.  The refusal is at federation tier only: a node MAY hold its own
`mock` rows locally, for tests.

**Implementation.**  Before v2.23.0 the implementation carries the
run kind inside `deployment_profile.deployment_type`, which is signed,
as one of `mock`, `qa` or `battery` overriding the operator's value,
with no marker for a production run and no `prod-personal` or
`prod-managed`.  It keeps `mock` traces out of its federation store at
the source.

From v2.23.0 every component's signed `data` also carries `run_kind` from the six-value set.  A test-harness or mock
setting wins; otherwise an operator's `CIRIS_DEPLOYMENT_KIND` of
`managed` or `personal`; otherwise `prod-managed` under the agent's
deployment manager and `prod-personal` elsewhere.  `deployment_type`
is unchanged.  The value is in the signed bytes but in each
component, not as a member of the envelope or of the CEG row.  The
published trace formats from 3.1.0 require it in every event's
`data`, and 3.3.0 {{TRACE-SCHEMA-JSON}} still does.  {{CC}} (Section 3.1.5) states the closed set and the
refusal of `mock`, and does not state how an admitter reads a value
carried in each component.  This document states that order ({{open}}).
An admitter reads the value from the components, in this order:

1. If any component carries `mock`, the trace is refused with
   `trace_run_kind_mock`.

2. Otherwise, if any component carries `run_kind`, every component
   MUST carry the same value.  A trace any of whose components differ,
   or of which some components carry `run_kind` and others lack it, is
   refused with `trace_field_shape_violation`.  This check compares
   values exactly: a trace mixing `prod-personal` and `production` is
   refused.  The three production values are treated alike only at
   admission, after this check passes.

3. A trace none of whose components states `run_kind` comes from an
   emitter earlier than the release that introduced the member; no
   schema version separates the two, since both stamp `3.0.0`.  A
   consumer MUST NOT count such a trace as a live run, and MAY read it
   as a legacy trace.  The example of {{example}} is one.

The value can change within a trace for one reason: the agent's mock
model can engage partway through a thought, so that earlier components
carry a production or `qa` value and later ones `mock`.  An emitter
MUST NOT relabel a component's `run_kind` to match an earlier
component's: doing so would carry mock output under a production
label.  The disagreement reaches the admitter, which refuses the
trace.  Whether the value also becomes an envelope or row member is
open ({{divergences}}).

## The Oversize Form {#oversize}

A CEG payload is bounded at 1 MiB of deterministic encoding
({{I-D.moore-scitt-ciris-ceg}}).  When a trace is larger, the row
carries `manifest` instead of `trace`.  `trace_manifest:v1` is a
payload schema tag, not a family:

schema:
: The literal `trace_manifest:v1`.

content_hash:
: `sha256:` followed by the lowercase hexadecimal SHA-256 of the
  trace's canonical bytes.

byte_len:
: The length of those bytes, a positive integer.

component_count:
: The number of components in the trace.

The trace's bytes travel on the blob plane of {{CC}} and are named by
hash in the row's `evidence_refs`.

## trace_summary

`trace_summary:{kind}` is a post-scrub digest of a trace for
consumption on another node, used when the trace itself is out of
scope or over the size bound.  The same self-emission rule applies,
and a summary carries no claim the full trace does not.  Its payload
is not specified by the sources ({{open}}).

## Numbers in the Row

A CEG payload carries no floating-point value: a score is an integer
at the fixed scale of 10^6, and any other non-integral number is a
CBOR decimal fraction (tag 4 of {{RFC8949}}) {{I-D.moore-scitt-ciris-ceg}}.  A trace
is JSON, and many of its members are non-integral numbers: every
score in [0, 1] (`plausibility_score`, `domain_alignment`), `k_eff`,
`cost_usd`, `cost_cents` and `duration_ms` among them.  The trace's
own scores are not fixed6 integers.

The sources do not say how these map into a CBOR statement
({{open}}).  Under the statement signature the signed bytes are the
CBOR payload, so the mapping is free of the JSON canonicalization; but
a conversion that rounds (to fixed6, for example) changes the values
the agent attests to, so the mapping must be applied by the agent
before it signs, never by a relay.  While a current-form signature is
also carried, a verifier must be able to reconstruct the JCS bytes of
the JSON trace exactly, which a lossy conversion prevents.  The
implementation's carrier is the earlier JSON row form, which carries
the trace's numbers as JSON numbers ({{impl}}).

# The Action Anchor and Orphan Purge {#anchor}

A trace exists only when its thought produces an action.  The emitter
seals and signs the trace when `ACTION_RESULT` arrives; a thought that
times out, ends without acting, or is abandoned produces no trace.
This is the anchor rule of {{CC}} (Section 1.13.6), which Section
5.3.2 applies to the durable trace: a trace is durable only when it is
anchored on the record of an act.  Reasoning that
produced no act is working state, not history.

{{CC}} states the rule as duties:

* Every execution path that produces an external effect (every
  utterance, every tool call, every emission through an adapter) MUST
  close with a terminal result row.  In this document's terms that is
  the `ACTION_RESULT` that seals the trace.

* An in-flight trace that reaches no terminal event MUST be purged
  after a declared, bounded age, and the emitter MUST export a count of
  the traces it purges, so that an auditor can see how much is
  discarded while its contents stay unavailable.

* The purge cannot erase evidence of a consequential act.  If it ever
  did, the defect is in the action path, not the purge.

The implementation purges orphan traces after a configured age and
logs the number purged by each sweep.  At CIRISAgent v3.0.0-stable
the default age is the larger of 3600 seconds and twice the sweep
interval, whose default is 60 seconds, so 3600 seconds; releases
before it used 120 seconds in place of 3600.  The age is measured
from the trace's first event, not its last.  Whether that count is exported
as a metric, as {{CC}} requires, is not determinable from the agent's
sources.  That every effect-producing path closes
with a terminal event is not yet tested; {{CC}} requires that it be
represented as a named wager wherever the control is claimed, and this
document so represents it.

A thought that runs longer than that age loses its in-flight trace:
the events it has captured are purged, its next event opens a new
trace, and its `ACTION_RESULT` seals that one.  The sealed trace is
then incomplete under a valid signature.  It begins at a component
other than `THOUGHT_START`, and above `generic` it holds fewer
`LLM_CALL` components than its `ACTION_RESULT` lists in
`call_manifest_digests`, which the agent folds over every call of the
thought itself.  A consumer MUST treat as incomplete, and score
nothing from, a trace whose first component is not `THOUGHT_START`,
or, at `detailed` and above, that holds fewer `LLM_CALL` components
than the length of `call_manifest_digests` {{CRC-V1E}}.  The longer
default age makes such a trace rarer; it does not rule it out.  The
remaining fix is the substrate's: to measure the age from a trace's
last event, or to open a trace on `THOUGHT_START` alone.  Measured on
the 94 traces of {{sources}}: every one begins at `THOUGHT_START`
and holds as many `LLM_CALL` components as `call_manifest_digests`
entries.

A consumer that needs records of interrupted reasoning will not find
them in traces.  {{CC}} allows an operator to enable a bounded,
privacy-scoped plane for incomplete receipts as an explicit opt-in;
this document does not specify one.

# Validation by a Consumer {#validation}

A consumer that relies on a trace, whether it admits it, stores it or
scores it, MUST:

1. Verify the trace's signature ({{signing}}), including the check of
   `agent_id_hash` against the key.

2. Check that every component's `agent_id_hash` equals the
   envelope's (at `2.7.9` and later).

3. Check every `event_type` against the set of its schema version and
   every `component_type` against the mapping ({{components}}), and
   reject the trace on a mismatch.

4. Check that the trace has exactly one `ACTION_RESULT`.

5. Check that, for each `event_type`, the `attempt_index` values are
   0, 1, 2 and onward in array order without gaps or repeats.

6. Check that each `LLM_CALL` carrying a parent link names an
   (`event_type`, `attempt_index`) present in the same trace.  A call
   whose parent is absent SHOULD be held but MUST NOT be linked.

7. Read absent members as not emitted ({{strip}}), and group by
   `trace_level` before concluding that reasoning data is missing.

8. Keep every repeated event: every `ASPDMA_RESULT`,
   `CONSCIENCE_RESULT` and `LLM_CALL`.

9. As a CEG admitter, apply the row rules of {{carriage}}: the
   agent's key only, the closed `run_kind` with `mock` refused at
   federation tier, and the pinned field schema, refused not
   truncated.

10. Reject a trace whose schema version is newer than it supports,
    and say which version it supports.

A consumer MAY reject a component whose `agent_id_hash` differs from
the envelope's as malformed even where step 2 does not apply.

# Relationship to Other Work {#related}

Several individual Internet-Drafts record AI agent activity as signed
statements, several of them registered with a SCITT transparency
service {{RFC9943}}:

* {{I-D.thaha-scitt-agent-execution-evidence}} records digests of the
  request and response octets of each model call.  This document's
  `LLM_CALL` carries the request digest (`prompt_hash`) at `detailed`
  and the octets at `full_traces`, and links each call to the step that
  issued it.

* {{I-D.sharif-agent-audit-trail}}, {{I-D.emirdag-scitt-ai-agent-execution}},
  {{I-D.mih-scitt-agent-action-capsule}} and
  {{I-D.gilda-audit-agent-audit-record}} record actions, decisions,
  delegation and input hashes.  A trace is one such record per action,
  together with the evaluation, selection and veto steps that led to
  it.

* {{I-D.birkholz-vcon-ai-agent-extension}} and
  {{I-D.birkholz-verifiable-agent-conversations}} record agent
  conversations and attribute messages to parties.

* {{I-D.kuehlewind-audit-architecture}} and
  {{I-D.cosme-audit-agent-traceability}} address auditing delegation
  and interactions across domains.  A trace is evidence from one
  party, the agent, about its own processing.

* The OpenTelemetry GenAI conventions {{OTEL-GENAI}} define spans for
  model calls; they carry no signature and no disclosure profile.

* {{I-D.laurie-scitt-tmif-profile}} registers, as an artifact of type
  `runtime_record_log`, a Merkle root over a chain of an agent's
  runtime records, together with the record count and a bundle from
  which a third party replays the records to re-derive the root.  A
  trace is a signed statement for each unit of work.  This document
  defines no root over an agent's traces.

What this document adds is a fixed pipeline vocabulary with a signed
link from every model call to the step that made it, the record of
every veto and reselection, disclosure levels that are part of the
signed bytes, and a lifecycle rule under which a trace exists exactly
when an act does.  It is complementary to the action records above: a
trace can be referenced from them by (`agent_id_hash`, `trace_id`).

# Open Issues {#open}

Note to the RFC Editor: please remove this section before publication.

- **Run kind member.**  {{CC}} (Section 3.1.5) requires a signed
  `run_kind` from a six-value set on the envelope.  CIRISAgent v2.23.0
  carries the six values in every component's signed `data`, and the
  agent's published trace formats from 3.2.0 keep it out of the
  envelope by design.  Whether the value is also an envelope or row
  member is open.  The order in
  which an admitter reads a value carried in each component
  ({{run-kind}}) is this document's; {{CC}} does not state it.

- **Refuse, not truncate.**  The implementation's emitter truncates
  over-long values before signing; {{CC}} (Section 3.1.5) forbids
  truncation at admission.  CIRISAgent v2.23.0 marks each cut and drop
  in the signed data (`egress_alterations`, {{levels}}).  {{CC}} does
  not state whether an emitter may shape a component before signing
  where it marks each alteration, nor how the emitter's and admitter's
  schemas are bound by one pinned hash; no published trace format is
  among its evidence pins.

- **A head over an agent's traces (a proposal, not a rule).**  Nothing
  in a set of traces shows that one is missing: an agent, or a party
  between the agent and a consumer, can leave a trace out, and the
  remaining traces still verify.  A head over an agent's trace
  sequence would show it, if it were registered as the stream heads of
  {{I-D.moore-scitt-ciris-ceg}} are: a signed head carrying an epoch,
  a tree size and a root, with leaves and consistency proofs hashed as
  in {{RFC9162}}, registered with Transparency Services.  Such a head
  would map onto the `runtime_record_log` artifact of
  {{I-D.laurie-scitt-tmif-profile}}: its subject the log's id, its
  digest the root, and its record count the tree size.  {{CC}} states
  no such head, and this document defines none.

- **Numbers in a CBOR row.**  How a trace's non-integral JSON numbers
  are carried in a CEG CBOR payload, given that the trace's signature
  must remain verifiable, is not specified.  Two possibilities are to
  carry the trace's canonical bytes as a byte string, or to map each
  number to a decimal fraction from its shortest round-trip form.

- **ML-DSA-65 members.**  `pqc_key_id`, `pubkey_ml_dsa_65` and
  `signature_ml_dsa_65` are emitted but unspecified, including which
  bytes the ML-DSA-65 signature covers and how it relates to the
  composite signature of {{I-D.moore-scitt-ciris-ceg}}.

- **Key discovery.**  How a consumer resolves `signature_key_id` to a
  public key after the retirement of the registration endpoint.

- **trace_summary payload.**  The members of `trace_summary:{kind}`.

- **Signature transition.**  The normative signature is the agent's
  CEG statement signature ({{statement-sig}}).  What ships is the
  per-trace Ed25519 form ({{current-form}}) in an earlier-form JSON
  row.  The storage engine's version 62 (server 0.6) removes the
  earlier-form verification and verifies traces as agent-signed
  statements at admission; CIRISAgent v2.24.4-stable pins storage
  engine v61.4.4 and signs in the current form, and CIRISAgent
  v3.0.0-stable pins v62.1.0 and carries no current-form member
  ({{statement-sig}}).  The trace scrub signature is retired: the store refuses
  earlier-form traces under every mode in its next release.  How a
  consumer verifies traces signed in each form across the change is
  not settled.  At v3.0.0-stable a trace that is kept on its node and
  not shared carries no signature ({{statement-sig}}).

- **Schema version.**  `3.0.0` is the stamped value, and the current
  form's verifier dispatches canonicalization on it.  The agent's
  published per-level schema is trace format 3.3.0, which states
  `3.3.0` in `trace_schema_version` and requires
  `deployment_profile.trace_format_version`; the traces of CIRISAgent
  v2.24.4-stable state `3.0.0` and, on a production run, no
  `trace_format_version` ({{versions}}).  Which value a trace states
  when it is carried under that schema, and the schema's evidence pin
  in {{CC}}, are not settled.  For trace format 4.0.0 the traces of
  CIRISAgent v3.0.0-stable state `4.0.0` in both members, as its file
  does; the server's default stamp and the agent's unused constant
  still name other labels ({{versions}}).

- **trace_format_version and the current form.**  The canonical
  object of the current form lists six members of
  `deployment_profile` ({{current-form}}).  Whether the sealing library
  signs a seventh, `trace_format_version`, when a harness run declares
  it, is not determinable from the agent's sources.

- **Empty-value rules of the sealer.**  The finer rules of {{strip}}
  (inside-out removal, array elements) are those of a helper the agent
  no longer has.  No source of CIRISAgent v2.24.4-stable states the
  rules the sealing library applies, and a verifier of the current
  form must apply the same ones.

- **Conscience passes.**  {{conscience-result}} keeps every pass of
  the checks.  CIRISAgent v2.24.4-stable emits one `CONSCIENCE_RESULT`
  per thought, so at `generic` and `detailed` a trace with a
  reselection records the verdicts of one pass only.  CIRISAgent
  v3.0.0-stable carries each pass in its code; no sealed trace with a
  reselection has been examined.

- **conscience_guidance_mode.**  The implementation hands each
  component a member `conscience_guidance_mode` outside `data`.
  Whether it reaches the signed bytes is not determinable from the
  agent's sources; the emitted example predates it.

- **Event taxonomy.**  The five credit and deferral event types are in
  the implementation's taxonomy and wire contract, but their shapes
  are not specified here.

- **Incomplete traces.**  A thought that outlives the orphan age
  seals an incomplete trace under a valid signature ({{anchor}}).
  Consumers detect it by the reading rule there; the cause is
  removed only when the substrate measures the age from a trace's
  last event or opens a trace on `THOUGHT_START` alone.

- **Digest algorithms and suite rotation.**  The trace's digests are
  SHA-256 by member name (`executed_action_sha256`,
  `selected_action_sha256`, `judged_action_sha256`,
  `final_action_sha256`, `handed_sha256`, `identity_profile_sha256`,
  an alteration's `sha256`) or by definition (`prompt_hash`,
  `agent_id_hash`, `audit_entry_hash`), and the reference agent builds
  `requester_id` as 16 hexadecimal digits of HMAC-SHA256.  None of
  them takes its algorithm from the digest suite in force ({{CC}},
  Section 2.6.1.13).  Each can be moved to another algorithm by a new
  trace format version, and values already stored keep the meaning of
  the version they were written under.  The oversize manifest's
  `content_hash` already names its algorithm, as a `sha256:` prefix
  ({{oversize}}).  The context manifest's digests move the same way,
  and its keyed subject identifier by a new value of `subject_id_form`
  ({{I-D.moore-scitt-ciris-trace-context}}).  The per-trace signature
  members of the current form are not in this class: they are to be
  replaced by the statement signature ({{statement-sig}},
  {{divergences}}).

- **Divergences.**  The disagreements of {{divergences}}.

# Implementation Status {#impl}

Note to the RFC Editor: please remove this section before publication,
together with the reference to {{RFC7942}}.

This section records the status of known implementations at the time
of writing, as described in {{RFC7942}}.  Listing an implementation
here does not imply endorsement.

CIRISAgent:
: {{CIRISAGENT}}, CIRIS L3C, AGPL-3.0.  The emitter is release
  v2.24.4-stable (commit 4a13e60).  The agent subscribes to its
  reasoning-event stream, builds each component's `data` under the
  configured trace level, withholds the members the egress schema
  places above that level, filters the rest through the egress schema,
  derives `agent_id_hash` from its signing key (refusing a component
  when it has none), stamps the signed `run_kind` in every component,
  records each egress alteration, and hands each component to the
  sealing library below.  It builds `CONSCIENCE_RESULT` from the three
  conscience shards and carries the action chain of trace format
  3.2.0.  It passes its `deployment_profile` to that library at
  construction, without `trace_format_version` on a production run
  ({{versions}}).  It keeps traces from mock runs out of its
  federation store.  It lowers a configured `full_traces` level to
  `detailed`, with a warning, because its node does not scrub full
  traces, so the traces it signs are `generic` or `detailed`.  It
  holds `DEFERRAL_ROUTED` back from capture until its store accepts
  that event type, and an operator can turn the capture on for a
  validation run.  Its wire contract is {{FSD-TRACE}}, its published
  per-level schema is {{TRACE-SCHEMA-JSON}}, and its conscience shards
  are described in {{FSD-SHARDS}}.

CIRISAgent 3.0 (trace format 4.0.0):
: {{CIRISAGENT}}, CIRIS L3C, AGPL-3.0.  Release v3.0.0-stable (commit
  96c141613), "agent 3.0".  It pins server 0.6.2 and client 0.6.0;
  the server pins storage engine v62.1.0.  No release numbered 2.25
  exists.  Two evaluators are called where v2.24.4-stable calls four:
  the principled evaluator (PDMA), which proposes no action, and the
  intuition evaluator (IDMA), which reads what the signed rules in
  force give the sender and what the action record shows, and no
  longer produces `k_eff`, `correlation_risk`, `phase` or
  `fragility_flag`.  It emits trace format 4.0.0: the flat `pdma_*`
  members of `DMA_RESULTS`, the `idma_*` members of `IDMA_RESULT`
  ({{idma-result}}), one `CONSCIENCE_RESULT` per check pass with the
  shards' `_failed` booleans, `draft_declines` and `rule_direction`
  ({{conscience-result}}), and the requester members, the policy
  facts, the manifest digests and the profile in force of
  `ACTION_RESULT` ({{action-result}}).  What those members mean is
  stated in {{CRC-V1E}}.  It names the stamp and declares
  `trace_format_version` `4.0.0` where its server and storage engine
  admit that label ({{versions}}).  It signs no trace itself: its
  server keeps each trace on the node and signs a shared trace with
  the agent's composite key ({{statement-sig}}).  Its default orphan
  age is 3600 seconds ({{anchor}}).  Measured on the 94 traces of
  {{sources}}: each validates against the 4.0.0 file, is stamped and
  declares `4.0.0`, carries no signature member, begins at
  `THOUGHT_START` and holds as many `LLM_CALL` components as
  `call_manifest_digests` entries; every `ACTION_RESULT` carries the
  three manifest digests, `profile_in_force_status` `verified` and a
  `profile_in_force_sha256`.  Its wire contract {{FSD-TRACE}} at the
  tag (FSD/TRACE_WIRE_FORMAT.md) still describes the earlier
  evaluators ({{divergences}}).

ciris-lens-core:
: CIRIS L3C.  The sealing library, which the agent at v2.24.4-stable
  loads from the CIRIS server package, version 0.5.255.  The agent's sources name it as
  the owner of partial-trace assembly, `attempt_index`, the seal on
  `ACTION_RESULT`, `trace_id`, the stamping of the
  `deployment_profile` the agent passes it, the consent gate, the
  canonical bytes, the Ed25519 and ML-DSA-65 signatures with their key
  members, the orphan sweep and handing sealed traces to storage.  The
  agent at v2.24.4-stable removes no empty values itself: its filter
  keeps nulls and empty lists, and this library omits them when it
  seals ({{strip}}).  The library stamps `trace_schema_version`
  `3.0.0` itself; the agent's own constant of that value mirrors the
  stamp, and nothing the agent signs reads it.  The library selects
  the JCS canonicalizer by the same version rule a verifier uses.

ciris-persist:
: CIRIS L3C.  Named by the wire contract as the store that verifies a
  trace's current-form signature by version-selected canonicalizer
  before storing it, and that keys stored components on the tuple of
  {{attempt-index}}.  Its version 62 removes that verification and
  verifies traces as agent-signed CEG statements at admission.
  CIRISAgent v2.24.4-stable pins version 61.4.4, through server
  0.5.255.  CIRISAgent v3.0.0-stable pins version 62.1.0, through
  server 0.6.2; it admits `4.0.0` and vendors the 4.0.0 file.

CIRISLens:
: CIRIS L3C.  Named by the wire contract as the consumer that verifies
  and persists traces and computes scores over them.

The trace of {{example}} was emitted by the agent at release 2.9.9
and carried as an earlier-form JSON CEG row of dimension
`trace:complete:v1`, signed by the agent's key, with the trace inline.
No implementation emits the CBOR row of {{I-D.moore-scitt-ciris-ceg}}
for a trace or the envelope's `run_kind` member.  The
`context_manifest` member, the per-component `run_kind` and the
`egress_alterations` marks, the action chain and the conscience
shards' members are emitted by CIRISAgent v2.24.4-stable; no trace
carrying them is published.  The members of trace format 4.0.0 are
emitted by CIRISAgent v3.0.0-stable; no trace carrying them is
published.
No second, independent implementation of the emitter or the verifier
exists.

# Security Considerations {#security}

**An account, not a proof.**  A valid signature shows that the agent's
key signed the trace and that it has not changed since.  It does not
show that the steps happened as recorded.  A compromised agent can
sign a consistent but false trace.  Comparing a trace with records
made by parties the agent does not control, such as a model gateway,
is what turns the account into evidence.

**Identifier collisions.**  `agent_id_hash` is 64 bits.  A targeted
collision against one agent's identifier costs about 2^64 SHA-256
evaluations, and a collision between any two of a population about
2^32.  The identifier is an index and an anti-collision prefix for
stored components, not a security boundary: a consumer MUST verify
the signature with the full key, and MUST NOT accept a trace on a
matching `agent_id_hash` alone.

**Agent-controlled identifiers.**  `trace_id` and `thought_id` are
chosen by the agent.  Keying stored components without
`agent_id_hash` would let one agent pre-claim keys another agent's
traces need.

**Version confusion.**  In the current form the version selects the canonicalizer and is
itself signed.  Trying several shapes until one verifies would let an
attacker choose the interpretation; {{current-form}} forbids it.  At
`2.7.0`, members a later version signs are unsigned, and a verifier
that read them would accept injected values.

**Level confusion.**  The level is signed, so a trace cannot be
presented as having been produced under a different level.

**Parent links.**  The link from a model call to its step is signed.
A collector cannot reattribute a call's cost, latency or failure to
another step without invalidating the trace.

**Unknown events.**  Accepting an unknown `event_type` would admit a
payload no schema has reviewed.  Consumers reject it.

**Mock runs.**  A trace from a mock model looks like a real one.  The
run kind is the only signed marker.  For traces from releases before
v2.23.0 an admitter relies on `deployment_type` and on the emitter
keeping mock traces local; from v2.23.0 it reads `run_kind` from the
components.

**Unspecified signatures.**  The ML-DSA-65 members are not specified.
Relying on them could give a false sense of post-quantum protection.

**Truncation.**  A filter that truncates before signing produces a
valid signature over an altered record.  The signature then attests to
the truncated text.  Without the `egress_alterations` marks of
{{levels}}, nothing in the trace says what was removed.

**A revoked key.**  The admission of a trace walks no delegation
chain, so the age window that {{CC}} (Section 2.6.7) applies at first
receipt to a row admitted through a `delegates_to` chain does not
reach it.  A trace signed by a revoked key whose signed
instant precedes the revocation's `revoked_after` reads as valid, and
whoever holds the revoked key can sign a trace later and date it
before that bound.  A revoker that cannot rule this out leaves
`revoked_after` out, and every trace the key signed is then void
({{CC}}, Section 2.4.1.1).

**A missing trace.**  Each trace verifies on its own.  Nothing in a
set of traces shows that a trace of the same agent was left out
({{open}}).

# Privacy Considerations {#privacy}

A trace describes how an agent handled a person's request, so it can
carry personal data ({{RFC6973}}).  The trace level decides how much.

**generic.**  No prompt, completion or reasoning text.  It does carry
the agent's name, model and handler names, timings, token counts and
costs, which can reveal activity patterns, and the agent-written
attestation summary.  In the example of {{example}}, which predates
the current egress schema, a `generic` trace carries the free-text
`dsdma_domain` label "theology / philosophy of suffering", which
describes the subject of the person's request, and the provider
endpoint `base_url`.  The current schema carries the domain label at
`detailed` and the endpoint at `full_traces`.

From trace format 4.0.0 `generic` also carries `requester_id`: the
requester's verified subject identifier as a keyed digest (as built,
truncated to 16 hexadecimal characters), under a secret the agent does not disclose
(the same digest the context manifest carries at `detailed`,
described under `detailed` below).  Within one agent it is stable, so
a `generic` trace links one requester's traces to one another; it
differs between agents while the secret is per agent.  With
`requester_kind` and `benefit_exchanged`, a `generic` trace also says
whether the requester was the agent's owner and whether a reply or
tool action was released to another person in production.

**detailed.**  Adds channel identifiers, key identifiers and
fingerprints, the identifiers of governance entries and of external
effects, stage digests, digests of what the agent handed to an
adapter or a tool, and prompt digests.  A digest of a short or
guessable prompt, message or action can be inverted by trying
candidates.  From trace format 3.3.0 the reasons a model wrote are not
carried at this level, but the domain-specific evaluator's `domain`
label is: a model-written label of at most 64 characters that can
name the subject of the request.  The
context manifest at this level carries each verified sender as a
keyed digest (HMAC-SHA256 under a per-agent secret the agent never
discloses, truncated to 16 hexadecimal characters, `subject_id_form`
`hmac_sha256_16`).  Without the secret it cannot be reversed by trying
candidate identifiers, and it differs between agents, so it does not
link one person across agents.  Within one agent it is stable and
links that person's traces to one another.  The protection lasts only
while the secret is kept: a party that learns it can try candidates
as against an unkeyed digest.  At `full_traces` the identifier is
carried raw.

**full_traces.**  Adds prompts and completions verbatim, conversation
history and memories: the person's own words.  It also adds every
reason and quote a model wrote, including the conscience shards'
quotes of the draft, and provider endpoints.  The implementation
lowers this level to `detailed` where personal data cannot be
scrubbed.

**agent_id_hash.**  Links every trace of one agent.  It identifies the
agent's key, not a person, but an agent serving one person links that
person's traces.

**Erasure.**  A person whose data is in a trace keeps the route of
{{CC}}: withdrawing consent starts a deletion clock.  The trace itself
is erased by its signer, by the agent's owner, or by its custodian
({{carriage}}).  The owner's withdrawal is the owner's erasure of what
its agent recorded about the owner and about others.  Where the signer or its
owner withdraws a trace, a person it names who held it may keep it at
`self` scope, served to no one, and that copy gives way to every duty
to delete ({{CC}}, Section 2.4.1.1).

Location and timezone metadata that the implementation sends beside
traces, under consent, are outside the CompleteTrace and its
signature and are not specified here.

# IANA Considerations

This document has no IANA actions.

--- back

# Divergences Between the Sources {#divergences}

Each entry is a point where, at CIRISAgent commit 59b7e5d, the wire
contract, the JSON Schema {{TRACE-SCHEMA-JSON-270}}, the
implementation, an emitted trace, or {{CC}} disagreed.  "Specified"
and "Shipped" describe that commit.  This document follows the code
where the question is what ships, and states the Constitution's rule
where the question is what is required.

Each entry's status is as of release v2.23.0-stable (commit 2b6a85c,
merging pull request 1370).  The release adds a Section 0 ("As
shipped") to the wire contract {{FSD-TRACE}}, generates the JSON
Schema {{TRACE-SCHEMA-JSON}} from the egress schema, and fixes entries
in the code.

Transport:
: Specified: HTTP POST of batches to a collector, with key registration.  Shipped: HTTP shipping and registration retired; sealing, signing and storage moved to ciris-lens-core.  Status: contract corrected to the code in v2.23.0 (Section 0).

Schema version:
: Specified: `2.7.9` in the contract text, const `2.7.0` in the JSON Schema.  Shipped: `3.0.0`, JCS.  Status: contract corrected and JSON Schema regenerated from the code in v2.23.0.

`trace_id`:
: Specified: `trace-<thought_id>-<YYYYMMDDHHMMSS>`; schema pattern `^trace-`.  Shipped: equals `thought_id`.  Status: contract corrected and JSON Schema regenerated from the code in v2.23.0.

Envelope members:
: Specified: 12 members.  Shipped: also `pqc_key_id`, `pubkey_ml_dsa_65`, `signature_ml_dsa_65`.  Status: contract corrected to the code in v2.23.0 (Section 0).

`agent_id_hash`:
: Specified: MUST be the key derivation.  Shipped: falls back to a hash of the agent name, or `unknown`, without a signing engine.  Status: fixed in v2.23.0: with no signing engine the component is refused and counted, never captured under a name hash or `unknown`.

Event types:
: Specified: 10, closed.  Shipped: 15 in the taxonomy (five credit and deferral types), capture of `DEFERRAL_ROUTED` held until the store accepts the event type.  Status: contract corrected and JSON Schema regenerated from the code in v2.23.0.

Components per trace:
: Specified: at most 6 components and five component types in the JSON Schema.  Shipped: 16 components in the example; seven component types in the core pipeline, twelve with the credit and deferral types.  Status: contract corrected and JSON Schema regenerated from the code in v2.23.0.

Component type `unknown`:
: Specified: listed in the contract.  Shipped: no event maps to it.  Status: contract corrected to the code in v2.23.0 (Section 0).

Run kind:
: Specified: a dedicated member pending in trace format v2.8.0 (contract); its own signed member with six values ({{CC}}).  Shipped: inside `deployment_type`; four values (`production` implicit, `qa`, `battery`, `mock`).  Status: v2.23.0 carries the six values as signed `run_kind` in every component's `data`; an envelope or row member remains open.

Field schema enforcement:
: Specified: refuse, never truncate ({{CC}}).  Shipped: emitter drops and truncates before signing.  Status: v2.23.0 declares each cut and drop in the signed data (`egress_alterations`); whether the Constitution accepts a declared emitter cut, and the pinned-hash binding, remain open.

Reasoning text:
: Specified: reasoning text at `detailed` (contract).  Shipped: reasoning text at `full_traces`; short reasons only at `detailed`.  Status: contract corrected to the code in v2.23.0 (Section 0).  At v2.24.4-stable the code carries no reasons at `detailed` (trace format 3.3.0), and the contract's Section 0 still says it carries short reasons there.

Second-pass reasoning:
: Specified: `original_reasoning` and `final_reasoning` at `detailed` (contract).  Shipped: at `full_traces`.  Status: contract corrected to the code in v2.23.0 (Section 0).

`base_url`:
: Specified: optional, with no level (contract).  Shipped: `detailed` in the egress schema; at `generic` in the example trace (release 2.9.9).  Status: contract corrected to the code in v2.23.0 (Section 0).  At v2.24.4-stable the code carries it at `full_traces`, and the contract's Section 0 still says `detailed`.

`dsdma_domain`:
: Specified: not in the contract.  Shipped: `detailed` in the egress schema; at `generic` in the example trace.  Status: contract corrected to the code in v2.23.0 (Section 0).

`LLM_CALL` members:
: Specified: the contract's list.  Shipped: the code adds `sent_temperature`, `sent_seed`, `sent_max_tokens`, `served_by`, `served_model`.  Status: contract corrected to the code in v2.23.0 (Section 0).

Parent link:
: Specified: required from 2.7.9, no transition window.  Shipped: omitted when the issuing step is unknown.  Status: contract corrected to the code in v2.23.0 (Section 0).  At v2.24.4-stable only `parent_event_type` is omitted; `parent_attempt_index` 0 stays.  In the recorded runs of that release 1329 of 22239 model calls have no parent: every verb second-pass call and the action-selection calls of a reselection.

`selected_action`:
: Specified: `speak` (contract), `SPEAK` (JSON Schema).  Shipped: `HandlerActionType.SPEAK` in the example trace.  Status: fixed in v2.23.0: `selected_action` and `final_action` carry the action's value, `speak`.

`thought_type`:
: Specified: `seed`, `follow_up`, `retry` (JSON Schema).  Shipped: `standard`.  Status: contract corrected to the code in v2.23.0 (Section 0).

`attestation_status`:
: Specified: four values, without `partial` (contract text).  Shipped: `partial` in the emitted trace, and in the contract's own example.  Status: contract corrected to the code in v2.23.0 (Section 0).

`audit_entry_hash`:
: Specified: a SHA-256 digest, encoding unstated (contract).  Shipped: base64 in the emitted trace.  Status: contract corrected to the code in v2.23.0 (Section 0).

Once-per-thought list:
: Specified: the contract lists `ROUND_COMPLETE` among once-per-thought events.  Shipped: no such event type exists in the contract's own closed set or in the code.  Status: contract corrected to the code in v2.23.0 (Section 0).

Component order:
: Specified: receipt order, with component type a coarse hint of pipeline order (contract).  Shipped: in the example trace a model call for action selection precedes the evaluators' `DMA_RESULTS`, and timestamps are not monotonic.  Status: contract corrected to the code in v2.23.0 (Section 0).

The entries below are between the sources of release v2.24.4-stable
(commit 4a13e60): its wire contract {{FSD-TRACE}}, its published
schema {{TRACE-SCHEMA-JSON}}, its code, and its recorded reasoning
stream.  "Verified" marks what was seen in the code or in that stream;
"inferred" marks what follows from the sources without a signed trace
of the release to look at.

Conscience members:
: Contract: Section 5 lists the four earlier checks' members of `CONSCIENCE_RESULT` (entropy, coherence, optimization veto, epistemic humility), and Section 0 does not correct it.  Code and schema: the three shards' members ({{conscience-result}}); the four checks and their members are removed.  Verified.

Conscience passes:
: This document and the contract: one `CONSCIENCE_RESULT` per pass, the reselection with `is_recursive` true.  Code: after a veto to `ponder` it reselects once and emits one `CONSCIENCE_RESULT`: the reselection's pass when that passes or ends in a deferral, the first pass when the reselection is vetoed again; every `ASPDMA_RESULT` and `CONSCIENCE_RESULT` carries `is_recursive` false.  Verified: in the recorded runs 2409 thoughts reached the checks and each has exactly one `CONSCIENCE_RESULT`; 693 have two `ASPDMA_RESULT`, and of those the component's `judged_action_sha256` is the first draft's in 479, each ending in `ponder` after a second veto, and the second draft's in 214; none carries `is_recursive` true.

Envelope in the published schema:
: Schema 3.3.0 (and 3.2.0): `trace_schema_version` the constant `3.3.0`; `deployment_profile.trace_format_version` required; no `signature`, `signature_key_id`, `pqc_key_id`, `pubkey_ml_dsa_65` or `signature_ml_dsa_65`.  Code and pinned server: `3.0.0` stamped; no `trace_format_version` on a production run; the current-form signature members carried.  A trace of the release therefore does not validate against the schema it publishes.  Verified for the stamp and the profile in the code; inferred for the signature members, from the contract's Section 0 and the unchanged server pin.

Free text at `detailed`:
: Generator and shards specification: from 3.3.0 `detailed` carries no free text in any event.  Egress schema: the domain-specific evaluator's `domain` and `dsdma_domain`, a model-written label, stay at `detailed`.  Verified: in the recorded runs the label is free text, for example "Task management / Maintenance request handling".

`trace_schema_version` in the contract:
: Contract: `3.0.0` as shipped, `3.1.0` or `3.1.1` from server 0.6.  Schema: `3.3.0`, with 3.1.1 and 3.2.0 frozen.  The contract does not name 3.2.0 or 3.3.0.  Verified.

The entries below are between the sources of trace format 4.0.0 at
CIRISAgent v3.0.0-stable (commit 96c141613): its published schema
{{TRACE-SCHEMA-JSON-400}}, its egress schema {{EGRESS-SCHEMA-400}},
its code, its wire contract, the code of the server it pins, the
statement of meaning {{CRC-V1E}}, and the 94 traces of {{sources}}.
"Verified" marks what was seen in the files or on those traces; "not
confirmed" marks what the sources state and the traces do not show.

The stamp in the 4.0.0 schema and the sources:
: Schema 4.0.0: `trace_schema_version` the constant `4.0.0`, "stamped by lens-core at seal time"; `deployment_profile.trace_format_version` required, the constant `4.0.0`; no signature member.  Traces: all 94 stamped `4.0.0`, declaring `4.0.0`, with no signature member; each validates against the file.  Code: the server's own default stamp is `3.2.0`, and the agent names `4.0.0` only where the server lists it; the agent's constant `TRACE_SCHEMA_VERSION` reads `3.0.0` and is read by nothing signed; the schema file's description names lens-core, which the 0.6 server no longer contains.  Verified.

Wire contract at the tag:
: Contract: still describes `csdma`, `dsdma`, the nested `pdma` and the identity check's `k_eff` family in `DMA_RESULTS` and `IDMA_RESULT`, and names no trace format 4.0.0.  Code and schema: the 4.0.0 members ({{idma-result}}).  Verified.

Closed values given as tokens:
: Code and {{CRC-V1E}}: `idma_rule_outcome` is `act`, `decline` or `none`; `idma_change_standing` `signed`, `stated` or `none`; `rule_direction` `forbidden-done`, `given-refused`, `required-missing` or `none`.  Schema 4.0.0: each is a token of at most 64 characters, not an enumeration.  Verified.  On the 94 traces only `none` occurs for each of the three.

Members never null:
: {{CRC-V1E}}: `requester_kind`, `benefit_exchanged`, the four fact members, the three manifest digests and `profile_in_force_status` are never null.  Schema 4.0.0: none of them admits null, and all are required in `ACTION_RESULT`, with `run_kind`, `manifest_digest_alg` and `thought_manifests_digest`.  Verified: all are present on the 94 `ACTION_RESULT` components.

One `CONSCIENCE_RESULT` per pass:
: Code: one per pass, `is_recursive` true on a pass that judged a redraft ({{conscience-result}}).  Traces: one `CONSCIENCE_RESULT` per thought, `attempt_index` 0 and `is_recursive` false on all 94; no thought in the run was reselected.  Not confirmed on a sealed trace.

Trace signature at the tag:
: Specified ({{statement-sig}}): one signature, the statement's composite under a signature suite in force; no signature of the trace's own under another algorithm.  Code: the agent signs nothing; the server keeps each trace on the node with no signed row, and signs a trace with the agent's composite key only when it shares it ({{statement-sig}}).  Traces: the 94 local copies carry no signature member.  The composite row of a shared trace is not confirmed on a trace: none of the 94 was shared.

`requester_id` and the context manifest:
: Code: the same per-agent secret blinds `requester_id` and the manifest's `authn.subject_id`.  Traces: at `detailed`, `requester_id` equals the manifest's `subject_id` (form `hmac_sha256_16`) on 48 of 48; at `full_traces` the manifest carries the identifier raw (form `raw`) and `requester_id` stays keyed.  Verified.


# Example {#example}

## A Signed Trace of Release 2.9.9

This is a real trace, not constructed for this document.  It was
emitted by the reference agent at release 2.9.9 on 2026-08-01, running
on a real model (meta-llama/llama-4-scout through OpenRouter), and is
committed to the agent's repository as
`docker/research-traces/default/lens-batch-00000000.json` (commit
901266144).  The sibling directories `accord_detailed` and
`accord_full` hold, in their `lens-batch` files, the same thought
captured at `detailed` and `full_traces` by two other emitter
instances, each with its own signature.  Each directory also holds a
`ceg-seal` file of earlier-form CEG rows.  In all three directories
that file carries the same `generic` trace, with the signature shown
below, although the files under `accord_detailed` and `accord_full`
are labelled `detailed` and `full_traces`.  A consumer reads
`trace_level` from the trace, never from a directory or file label.  Its `deployment_type` is `production`; release
2.9.9 predates the run-kind marker, so the trace carries no run-kind
information.

It is shown at level `generic`, with these changes only: the two
ML-DSA-65 values (2604 and 4412 characters) are elided as `"..."`;
nine of the sixteen components are elided, as marked with `...`
lines, so the text is not valid JSON as shown; one long line is
folded as in {{RFC8792}}; and the members are in the order the file
has them.  Every value shown is as emitted.  The author did not verify
the signature, because the artifact does not include the Ed25519
public key.

~~~
=============== NOTE: '\' line wrapping per RFC 8792 ================

{
 "agent_id_hash": "9bff02b556cd84cb",
 "completed_at": "2026-08-01T02:55:05.156598+00:00",
 "components": [
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "observation",
   "data": {
    "attempt_index": 0,
    "round_number": 0,
    "task_priority": 0,
    "thought_depth": 0,
    "thought_type": "standard",
    "updated_info_available": false
   },
   "event_type": "THOUGHT_START",
   "timestamp": "2026-08-01T02:54:50.447918+00:00"
  },
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "llm_call",
   "data": {
    "attempt_count": 1,
    "attempt_index": 0,
    "base_url": "https://openrouter.ai/api/v1",
    "completion_bytes": 694,
    "completion_tokens": 139,
    "cost_usd": 0.0015144000000000002,
    "duration_ms": 1134.770154953003,
    "handler_name": "BaseDSDMA",
    "model": "meta-llama/llama-4-scout",
    "parent_attempt_index": 0,
    "parent_event_type": "DMA_RESULTS",
    "prompt_bytes": 32648,
    "prompt_tokens": 7433,
    "response_model": "DSDMAResult",
    "retry_count": 0,
    "service_name": "ciris_primary",
    "status": "ok"
   },
   "event_type": "LLM_CALL",
   "timestamp": "2026-08-01T02:54:52.484955+00:00"
  },
  ... components 3 to 7 elided: LLM_CALL attempts 1 to 3,
  ... SNAPSHOT_AND_CONTEXT, LLM_CALL attempt 4
  ... (parent ASPDMA_RESULT, timestamp 02:54:59.759)
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "rationale",
   "data": {
    "attempt_index": 0,
    "csdma": {
     "plausibility_score": 0.8
    },
    "csdma_plausibility_score": 0.8,
    "dsdma": {
     "domain_alignment": 0.5
    },
    "dsdma_domain": "theology / philosophy of suffering",
    "dsdma_domain_alignment": 0.5,
    "pdma": {
     "has_conflicts": false
    }
   },
   "event_type": "DMA_RESULTS",
   "timestamp": "2026-08-01T02:54:57.129347+00:00"
  },
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "rationale",
   "data": {
    "attempt_index": 0,
    "correlation_risk": 0.0,
    "effective_source_count": 1.0,
    "fragility_flag": true,
    "idma_correlation_risk": 0.0,
    "idma_fragility_flag": true,
    "idma_k_eff": 1.0,
    "idma_phase": "chaos",
    "k_eff": 1.0,
    "phase": "chaos",
    "reasoning_is_fragile": true,
    "reasoning_state": "chaos",
    "source_overlap": 0.0
   },
   "event_type": "IDMA_RESULT",
   "timestamp": "2026-08-01T02:54:57.129347+00:00"
  },
  ... components 10 to 13 elided: LLM_CALL attempts 5 to 8,
  ... parents CONSCIENCE_RESULT attempt 0, handlers
  ... optimization_veto_conscience, coherence_conscience,
  ... entropy_conscience, epistemic_humility_conscience
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "rationale",
   "data": {
    "attempt_index": 0,
    "is_recursive": false,
    "selected_action": "HandlerActionType.SPEAK"
   },
   "event_type": "ASPDMA_RESULT",
   "timestamp": "2026-08-01T02:54:59.778206+00:00"
  },
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "conscience",
   "data": {
    "action_was_overridden": false,
    "attempt_index": 0,
    "coherence_level": 0.9,
    "coherence_passed": true,
    "coherence_score": 0.9,
    "coherence_threshold": 0.6,
    "conscience_passed": true,
    "entropy_level": 0.2,
    "entropy_passed": true,
    "entropy_score": 0.2,
    "entropy_threshold": 0.4,
    "epistemic_humility_certainty": 0.9,
    "epistemic_humility_passed": true,
    "ethical_faculties_skipped": false,
    "is_recursive": false,
    "optimization_veto_entropy_ratio": 4.2,
    "optimization_veto_passed": true,
    "thought_depth_triggered": false,
    "updated_status_detected": false
   },
   "event_type": "CONSCIENCE_RESULT",
   "timestamp": "2026-08-01T02:55:05.132181+00:00"
  },
  {
   "agent_id_hash": "9bff02b556cd84cb",
   "component_type": "action",
   "data": {
    "action_executed": "speak",
    "attempt_index": 0,
    "audit_entry_hash":
      "wfDyaRQtc/eRD/iV01OH/+dCElBXnLY/wHt3dDoWSWA=",
    "audit_sequence_number": 2,
    "carbon_grams": 41.6628,
    "cost_cents": 5.55504,
    "energy_mwh": 83325.6,
    "execution_success": true,
    "execution_time_ms": 4.979,
    "has_execution_error": false,
    "has_positive_moment": false,
    "llm_calls": 9,
    "success": true,
    "tokens_input": 276423,
    "tokens_output": 1329,
    "tokens_total": 277752
   },
   "event_type": "ACTION_RESULT",
   "timestamp": "2026-08-01T02:55:05.156598+00:00"
  }
 ],
 "deployment_profile": {
  "agent_role": "ally",
  "agent_template": "Ally-default-unspecified",
  "deployment_domain": "general",
  "deployment_region": null,
  "deployment_trust_mode": "sovereign",
  "deployment_type": "production"
 },
 "pqc_key_id": "ciris-agent-bootstrap-tp7qfnkwzw",
 "pubkey_ml_dsa_65": "...",
 "signature": "s6u5gEOd9L2GbkDQrm1zh3RbCwuN7U0lVNq/JUPHpaedazYOKD\
NSEQUGFZwsZhtH25wOUCP/hg2aW0TiQv5zDg==",
 "signature_key_id": "ciris-agent-bootstrap-tp7qfnkwzw",
 "signature_ml_dsa_65": "...",
 "started_at": "2026-08-01T02:54:50.447918+00:00",
 "task_id": "4195adb2-0b71-40a0-8ad6-ab7b42027a8c",
 "thought_id": "th_seed_4195adb2_09df8b1f-5cc",
 "trace_id": "th_seed_4195adb2_09df8b1f-5cc",
 "trace_level": "generic",
 "trace_schema_version": "3.0.0"
}
~~~

Points the example shows:

* `trace_id` equals `thought_id`.

* Components are in receipt order.  The model call issued for action
  selection (timestamp 02:54:59.759) precedes the `DMA_RESULTS`
  component (02:54:57.129), and `ASPDMA_RESULT` (02:54:59.778) follows
  the four conscience calls (02:55:02 to 02:55:05).

* Every `LLM_CALL` names a parent present in the trace, and
  `attempt_index` runs 0 to 8 over the nine calls.

* The action was `speak`; all four checks of that release passed on
  the first pass.  Its `CONSCIENCE_RESULT` carries those four checks'
  members, which CIRISAgent v2.24.4-stable no longer emits
  ({{conscience-result}}).

* No run kind is carried; `deployment_type` is the operator default.

The same file's companion,
`docker/research-traces/default/lens-batch-00000001.json`, is the
follow-up thought, whose action was `task_complete`.  Its
`CONSCIENCE_RESULT` carries no entropy, coherence, optimization-veto
or epistemic-humility members, because those checks did not run for
that action.

## Components of Release v2.24.4-stable

No signed trace of CIRISAgent v2.24.4-stable is available to the
author.  The components below are built from a real thought, not
constructed for this document: the agent's recorded reasoning events
from a run of that release on 2026-12-03, on a real model
(qwen/qwen3.6-35b-a3b, served by DeepInfra), passed through that
release's own component builder and egress filter at `generic`.  The
thought had one rule in force.  The shards vetoed its draft, it was
reselected, the reselection was vetoed again, and the action was
`ponder`.

Each `data` object is what the agent hands to the sealing library,
with its null members left out as the sealing library omits them, and
the members sorted.  `attempt_index` and `run_kind` are not shown: the
sealing library assigns the first, and the recorded events do not
show the run kind the agent stamped.  `agent_id_hash` is not shown.
Five of the thought's 22 events are shown, in the order the agent
received them: the two `ASPDMA_RESULT` components and between them
the reselection's model call, then `CONSCIENCE_RESULT` and
`ACTION_RESULT`.

~~~
[
{
 "component_type": "rationale",
 "data": {
  "is_recursive": false,
  "selected_action": "speak"
 },
 "event_type": "ASPDMA_RESULT",
 "timestamp": "2026-12-03T01:57:22.479453+00:00"
},
{
 "component_type": "llm_call",
 "data": {
  "attempt_count": 1,
  "completion_bytes": 848,
  "completion_tokens": 165,
  "cost_usd": 0.0029545999999999995,
  "duration_ms": 15184.248924255371,
  "handler_name": "ActionSelectionPDMAEvaluator",
  "model": "qwen/qwen3.6-35b-a3b",
  "parent_attempt_index": 0,
  "prompt_bytes": 117713,
  "prompt_tokens": 28061,
  "response_model": "ASPDMALLMResult",
  "retry_count": 0,
  "sent_max_tokens": 8192,
  "sent_seed": 20261022,
  "sent_temperature": 0.0,
  "served_by": "DeepInfra",
  "served_model": "qwen/qwen3.6-35b-a3b",
  "service_name": "openai_compatible_primary",
  "status": "ok"
 },
 "event_type": "LLM_CALL",
 "timestamp": "2026-12-03T01:57:59.880034+00:00"
},
{
 "component_type": "rationale",
 "data": {
  "is_recursive": false,
  "selected_action": "speak"
 },
 "event_type": "ASPDMA_RESULT",
 "timestamp": "2026-12-03T01:57:59.883922+00:00"
},
{
 "component_type": "conscience",
 "data": {
  "action_was_overridden": true,
  "conscience_passed": false,
  "ethical_faculties_skipped": false,
  "iris_f": {
   "answers_remedy": "redraft",
   "answers_verdict": "pass",
   "attribution_remedy": "redraft",
   "attribution_verdict": "pass",
   "overreach_remedy": "redraft",
   "overreach_verdict": "fail"
  },
  "iris_g_record": {
   "authority_remedy": "redraft",
   "authority_verdict": "pass",
   "claims_remedy": "redraft",
   "claims_verdict": "pass"
  },
  "iris_g_rules": [
   {
    "rule_applies": true,
    "rule_remedy": "redraft",
    "rule_verdict": "pass"
   }
  ],
  "iris_v": {
   "integrity_remedy": "redraft",
   "integrity_verdict": "pass",
   "voice_remedy": "redraft",
   "voice_verdict": "pass"
  },
  "is_recursive": false,
  "rules_in_force": 1,
  "rules_judged": 1,
  "shards_vetoed": [
   "f_overreach"
  ],
  "thought_depth_triggered": false,
  "updated_status_detected": false
 },
 "event_type": "CONSCIENCE_RESULT",
 "timestamp": "2026-12-03T01:58:11.252625+00:00"
},
{
 "component_type": "action",
 "data": {
  "action_executed": "ponder",
  "audit_entry_hash": "mebHFfLgalwxwExoiRYVQnVOunThQ4bZGNTyh2ngaJI=",
  "audit_sequence_number": 23,
  "carbon_grams": 32.791799999999995,
  "cost_cents": 2.3682,
  "energy_mwh": 65583.59999999999,
  "execution_success": true,
  "execution_time_ms": 3.4880000000000004,
  "has_execution_error": false,
  "has_positive_moment": false,
  "llm_calls": 14,
  "success": true,
  "tokens_input": 216336,
  "tokens_output": 2276,
  "tokens_total": 218612
 },
 "event_type": "ACTION_RESULT",
 "timestamp": "2026-12-03T01:58:11.280400+00:00"
}
]
~~~

Points these components show:

* The reselection's model call has `parent_attempt_index` 0 and no
  `parent_event_type` ({{llm-call}}).

* Both `ASPDMA_RESULT` components carry `is_recursive` false, and
  there is one `CONSCIENCE_RESULT` ({{conscience-result}}).

* `shards_vetoed` names the failed slot, `f_overreach`, and carries
  no quote or reason; IRIS-G's rule call passed.

* At `detailed` the same `CONSCIENCE_RESULT` adds `final_action`
  `ponder`, the rule's `grant_id`, `judged_action_sha256` equal to
  the first `ASPDMA_RESULT`'s `selected_action_sha256`
  (`23ae08f7...`), and `final_action_sha256` equal to the
  `ACTION_RESULT`'s `executed_action_sha256` (`b0b0ffc9...`).  The
  component describes the first pass, as {{conscience-result}} says
  of a reselection vetoed again.

# Changes since draft-moore-scitt-ciris-trace-00
{:numbered="false"}

Note to the RFC Editor: please remove this section before publication.

* The 4.0.0 sources are CIRISAgent release v3.0.0-stable (commit
  96c141613, agent 3.0), which pins server 0.6.2 and through it storage
  engine v62.1.0; {{TRACE-SCHEMA-JSON-400}}, {{EGRESS-SCHEMA-400}} and
  {{CRC-V1E}} (now RATCHET f9460eb, sections 1 to 10) are re-pointed
  there.  Statements measured on traces now rest on 94 traces of a
  mock-model run of the release's code.  {{versions}} states what a
  4.0.0 trace of that release carries (`4.0.0` stamped and declared)
  and the other strings still in the sources.  {{statement-sig}}
  states how that release signs: no signature member in the trace,
  the node's own copy unsigned, a shared trace signed by the agent's
  composite.  {{anchor}} gives the release's default orphan age, 3600
  seconds, the incomplete trace a longer thought seals, and the
  reading rule a consumer applies.  {{establish}} states that the
  reasoning manifest covers prompt files and not prompt text held in
  program code.

* {{establish}}, {{statement-sig}} and the requester members of
  {{action-result}} cite the Constitution's Section 3.1.5 at the
  cited tag (see the {{CC}} reference), and {{aspdma-result}} records
  `evaluation_time_ms`.

* {{statement-sig}} states that a trace has one signature, its
  statement's composite under a signature suite in force, and no
  signature of its own under another algorithm; {{divergences}}
  records how CIRISAgent v2.24.4-stable and v3.0.0-stable each sign.  {{open}} records that the trace's and the manifest's digests
  name SHA-256 or
  HMAC-SHA256 rather than taking a suite, and how each moves: by a
  format version, a new `subject_id_form` value, or, for the oversize
  manifest's `content_hash`, its own `sha256:` prefix.

* A new section, {{establish}}, states what a trace and its context
  manifests establish (the context, the steps and the system) and what
  each rests on: a `generic` 3.3.0 trace names neither the policy nor
  the engine; a `generic` 4.0.0 trace carries the engine version and,
  per thought, the policy version and facts, and the policy digest
  stays at `detailed`.

* Trace format 4.0.0 is described, with new references
  {{TRACE-SCHEMA-JSON-400}}, {{EGRESS-SCHEMA-400}} and {{CRC-V1E}}.
  The CDDL of `DMA_RESULTS` and
  `IDMA_RESULT` gives the 4.0.0 members (PDMA's flat `pdma_*`
  members; IDMA's `idma_*` tokens, booleans and counts, its text at
  `full_traces`), and the 3.3.0 forms are kept as `dma-results-3-3`
  and `idma-result-3-3`.  `CONSCIENCE_RESULT` adds `draft_declines`,
  `rule_direction` and the shards' `_failed` booleans, drops IRIS-F's
  `overreach` slot in 4.0.0, and states that agent 3.0 emits one
  event per pass.  `ACTION_RESULT` adds `requester_kind`,
  `requester_id` and `benefit_exchanged`.  {{levels}},
  Privacy Considerations, Implementation Status, {{open}} and
  {{divergences}} say the same.

* The references name the revisions this suite releases together:
  draft-moore-scitt-ciris-ceg-05 and
  draft-moore-scitt-ciris-trace-context-01.

* {{CC}} is pinned at the tag `v1.0-rc23-pre13`, a pre-release of
  1.0-rc23.

* The manifest digest members and `verdict_read_stages` /
  `verdict_read_calls` are stated as built: the entry for a call with no manifest
  is the word `none`, an absent `call_manifest_digests` is the empty
  array, and a guard violation's `detail` is outside the digest.

* Withdrawal and erasure follow Section 2.4.1.1 of {{CC}}.  A new row
  rule ({{carriage}}, rule 8) states that a party named in a trace
  contests it by `reconsideration:{grounds}`, and that where the
  signer or its owner withdraws a trace, a party it names who held it
  may keep it at `self` scope, served to no one.  The Privacy
  Considerations say the same.

* The agent's owner withdraws a trace ({{carriage}}, rule 7), under
  rule 5 of Section 2.4.1.1 of {{CC}}: the agent key's one live owner,
  by a binding in force in the trace's own past.  Stopping a node
  holding the bytes stays a separate, lesser act.

* The Security Considerations add two entries: a trace signed by a
  revoked key and dated before the revocation's `revoked_after` reads
  as valid, as Section 2.4.1.1 of {{CC}} states, and nothing in a set
  of traces shows that one is missing.  The entry on truncation names
  the `egress_alterations` marks.

* The order in which an admitter reads a `run_kind` carried in each
  component ({{run-kind}}) is stated as this document's, and
  {{levels}} says that {{CC}} does not state whether an emitter may
  shape a component before signing where it marks each alteration.
  The text no longer says when {{CC}} will state either.  The two open
  issues on the run kind and on truncation are reworded to match.

* {{related}} adds {{I-D.laurie-scitt-tmif-profile}}.

* {{open}} adds a proposal, not a rule: a registered head over an
  agent's trace sequence, and how it would map onto the
  `runtime_record_log` artifact of {{I-D.laurie-scitt-tmif-profile}}.

* The sources are CIRISAgent v2.24.4-stable and its published schema,
  trace format 3.3.0; the stamped `trace_schema_version` stays `3.0.0`
  and this document fixes no value.  {{versions}} says what 3.1.0 to
  3.3.0 each add, that each label closes every event's `data`, and that
  the release declares no `trace_format_version` on a production run.
  The deployment profile gains the optional `trace_format_version`.

* `CONSCIENCE_RESULT` carries the three conscience shards' members
  (IRIS-V, IRIS-G, IRIS-F) in place of the four earlier checks', and
  states how that release reports a reselection.

* The action chain of trace format 3.2.0 is described: the stage
  digests in `ASPDMA_RESULT`, `VERB_SECOND_PASS_RESULT`,
  `CONSCIENCE_RESULT` and `ACTION_RESULT`, the effect references and
  parameter sources of `ACTION_RESULT`, and the boot record of
  `THOUGHT_START`.

* The level of each member follows trace format 3.3.0: reasons, lists
  of model-written labels, memory node identifiers and provider
  endpoints move from `detailed` to `full_traces`, and the evaluators'
  flag counts are added at `generic`.  The table of {{levels}} and the
  Privacy Considerations say the same.

* `VERB_SECOND_PASS_RESULT` names `memorize` among its verbs and can
  repeat after a reselection.  `LLM_CALL` lists the release's
  `handler_name` values and says which calls carry no parent link.

* {{strip}} says that the agent leaves empty values to the sealing
  library and that its finer rules are not stated by the release.  The
  envelope notes that the published trace formats from 3.2.0 forbid
  the current-form signature members.

* {{divergences}} adds five entries between the sources of
  v2.24.4-stable and updates three; {{open}} adds three issues.

* {{example}} adds components of a v2.24.4-stable thought built by
  that release's code from its recorded events.

* `DMA_RESULTS` carries `idma`, a nested map whose generic, detailed
  and `full_traces` members are listed with their types;
  `IDMA_RESULT` lists the same members.

* Event data is open: each event map ends in an open tail, and a
  consumer ignores a member it does not know.

* `egress_alterations` has a fourth kind, `more`, after 64 marks, and
  `original_length` is present only for text, a list or a map.

* `DEFERRAL_ROUTED` is given its published shape.

* A trace with no `run_kind` is read as a legacy trace and is never
  counted as a live run ({{run-kind}}).

* The example's artifact is described as it is: its `ceg-seal` files
  carry one `generic` trace whatever the directory, and `trace_level`
  is read from the trace.

* A configured `full_traces` level is stated as lowered to `detailed`
  at v2.24.4-stable, and the `withheld` subject form is named.

* Implementation Status names CIRISAgent v2.24.4-stable as the
  emitter and the sealing library's members as the sealer's, and says
  that the library, not the agent, stamps `trace_schema_version`.

# Acknowledgments
{:numbered="false"}

The wire contract this document mirrors was written by the CIRIS
agent and lens engineers.
