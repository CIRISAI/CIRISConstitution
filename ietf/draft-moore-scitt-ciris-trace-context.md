---
title: "Context Manifests: Prompt Context Provenance for AI Agent Decision Traces"
abbrev: "Context Manifests"
category: info
submissiontype: IETF
docname: draft-moore-scitt-ciris-trace-context-latest
number:
date: 2026-12-07
v: 3
area: "Security"
workgroup: "Supply Chain Integrity, Transparency, and Trust"
keyword:
 - AI agent
 - provenance
 - transparency
 - prompt
 - ablation
 - formal verification
venue:
  github: "CIRISAI/CIRISConstitution"
  latest: "https://github.com/CIRISAI/CIRISConstitution/tree/main/ietf"

author:
 -
    fullname: Eric Moore
    organization: CIRIS L3C
    email: eric@ciris.ai

normative:
  RFC5646:
  RFC6234:
  RFC8610:
  RFC8949:
  RFC9052:
  I-D.moore-scitt-ciris-ceg:
    title: "Signed Attestation Rows of the CIRIS Epistemic Grammar and Their Relationship to SCITT"
    author:
      - name: Eric Moore
    date: 2026-11
    seriesinfo:
      Internet-Draft: draft-moore-scitt-ciris-ceg-05
  I-D.moore-scitt-ciris-trace:
    title: "Signed Reasoning Traces of CIRIS Agents"
    author:
      - name: Eric Moore
    date: 2026-11
    seriesinfo:
      Internet-Draft: draft-moore-scitt-ciris-trace-01

informative:
  RFC7942:
  RFC8785:
  RFC9943:
  I-D.thaha-scitt-agent-execution-evidence:
  I-D.durga-wimse-ctx-isolation:
  I-D.sharif-agent-audit-trail:
  I-D.emirdag-scitt-ai-agent-execution:
  I-D.mih-scitt-agent-action-capsule:
  I-D.birkholz-vcon-ai-agent-extension:
  I-D.gilda-audit-agent-audit-record:
  I-D.kuehlewind-audit-architecture:
  I-D.birkholz-verifiable-agent-conversations:
  I-D.cosme-audit-agent-traceability:
  CRC-V1E:
    title: "crc-v1e: the scoring projection for agent 3.0, trace schema version 4 (release/calibration/crc-v1e/README.md), RATCHET commit 2e9a679"
    author:
      - org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/RATCHET/blob/2e9a679/release/calibration/crc-v1e/README.md
    annotation: "Sections 1, 5, 7, 8, 9 and 10 state what the members of trace format 4.0.0 mean. The file is marked specification only; it ships no calibration values. Commit 2e9a679155056d99be3de2393b74110fc1350ff4 is on RATCHET's master branch and is not tagged."
  AUDIT-CHARTER:
    title: "Agent Use of Delegation and Interaction Traceability (AUDIT) Working Group Charter (draft)"
    author:
      - org: AUDIT BoF proponents
    date: 2026
    target: https://github.com/mirjak/audit-bof-preparation/blob/main/audit-charter.md
  TLA:
    title: "Specifying Systems: The TLA+ Language and Tools for Hardware and Software Engineers"
    author:
      - name: Leslie Lamport
    date: 2002
    seriesinfo:
      ISBN: 0-321-14306-X
  OTEL-GENAI:
    title: "Semantic Conventions for Generative AI Systems"
    author:
      - org: OpenTelemetry
    target: https://opentelemetry.io/docs/specs/semconv/gen-ai/
  CC:
    title: "CIRIS Constitution, pre-release tag v1.0-rc23-pre17"
    author:
      org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/CIRISConstitution/tree/v1.0-rc23-pre17
    annotation: "The tag v1.0-rc23-pre17, a pre-release of 1.0-rc23, is commit 844d6eddf4b0655cdc72142da786d6a012c99c7d. It contains the paragraphs of Section 3.1.5 headed 'A trace names its context set by digest', 'A trace names its owner', 'A trace has one signature' and 'Every trace names whom it served, blinded', and Sections 2.4.1.1, 2.6.1.6, 2.6.1.13 and 3.1.9.1, which this document cites."
  CC-RC23:
    title: "CIRIS Constitution, branch rc23 at commit b5d2399"
    author:
      org: CIRIS L3C
    date: 2026-12
    target: https://github.com/CIRISAI/CIRISConstitution/tree/b5d239912209633d0ceaa7032d82fb8d34b51e70
    annotation: "Commit b5d239912209633d0ceaa7032d82fb8d34b51e70 of the branch rc23, after the tag v1.0-rc23-pre17. Its Section 3.1.2.1 ('Agent text manifest statement') names the accord, template and reasoning manifests an agent loads and requires the agent to verify all three before it acts, and its Section 3.1.5 paragraph 'A trace names its manifests and the profile in force' names the trace members that carry their digests. Neither text is in v1.0-rc23-pre17."
  CIRISAGENT:
    title: "CIRISAgent"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent
  FORMAL:
    title: "H3ERE context-flow model (TLA+), vendored at CIRISAgent 59b7e5d"
    author:
      - org: CIRIS L3C
    target: https://github.com/CIRISAI/CIRISAgent/tree/59b7e5d/formal/h3ere_ctxflow

--- abstract

An AI agent that acts on a person's behalf makes each decision through
several calls to language models: one stage drafts an action, others
evaluate it, and others may veto it.  What each call was given decides
what it can judge.  A record of the action alone cannot show whether a
judging stage lacked a rule the drafting stage had, whether untrusted
text reached a stage designed never to see it, or whether a stage was
prompted in a language other than the one the person used.

This document specifies a per-call context manifest.  It describes
every contiguous piece of text placed into a model call (a segment) by
what it is, where it came from, how far it can be trusted, which
authority stands behind it, how long it lives, and which language it is
in.  It specifies a closed-vocabulary context policy that says which
stage may and must receive which kinds of segment, ablation stubs that
stand in for text withheld from a stage, and the checks a verifier runs
against the manifest and against the bytes actually sent.  It states
the safety properties of the policy as invariants checked by a model
checker.  The context manifest is self-contained and independent of
any trace format: it can be the payload of a SCITT Signed Statement, or
a member of any agent trace.  One binding, to the CIRIS agent trace, is
given in this document.

--- middle

# Introduction

Several Internet-Drafts record what an AI agent did: the tool it called,
the authorization it held, the decision it reached, and a digest of the
model input ({{related}}).  They answer "what was done, by whom, under
whose authority".  They do not answer a question that comes before it:
what was each model call actually given, and was it supposed to be
given that?

The question matters because an agent's decision is not one model call.
A multi-stage agent drafts an action in one call, completes it in
another, scores the situation in others, and lets judges veto the draft
in others ({{model}}).  Some judges are deliberately denied the
untrusted text the drafter saw, so that a persuasive request cannot
argue a judge out of its veto.  This is input ablation.  Each call is
given a different selection of rules, identity, history and user text,
and a decision is only as good as what each call was given.

The agent this document was developed against, the CIRIS agent
{{CIRISAGENT}}, is one such agent: a decision passes through up to
fourteen call sites in those four roles.  Measurement of that agent,
before the mechanism in this document existed, found failures that no
action record could show ({{measured}}):

* A rule a Wise Authority (the agent's human overseer) had stated
  reached the drafter, but almost never the two ablated judges.  The
  judges then vetoed compliant replies as "invented policy".

* The reason for a veto never reached the stage asked to revise the
  draft (0 of 162 retries).

* Raw user text reached the ablated judges inside a system-built record
  of earlier actions, in about a third of first-pass calls.  The
  ablation leaked.

* A user's self-chosen display name was laid out where a verified
  identity belonged.

All four were found by pattern-matching 42,998 prompts after the fact.
Each could occur in any agent whose calls play different roles and
some of whose judges are denied untrusted text.  That is a reading, not
a measurement: the evidence is one agent run with one model
({{measured}}), and no single-call, planner-executor or multi-agent
design has been measured.  This document makes
the same facts a record of every call, signed when the trace is
shared, in a form any such agent
can emit and any verifier can check.
The CIRIS agent is the reference implementation, and its trace is one
carrier of the record ({{carrying}}).

## What This Document Adds

Five properties distinguish the context manifest from the agent trace
drafts surveyed in {{related}}.  As far as the author has found, none of them
is specified elsewhere for agent traces.

1. **Provenance of each piece of context.**  Each segment carries its
   kind, provenance, source, trust level and lifecycle, and the
   authentication, authorization and accounting records that make it
   binding ({{taxonomy}}).  Trust propagates: a segment is no more
   trusted than any segment whose bytes it contains.

2. **Withholding with a record.**  A stage may be given a stub in place
   of a segment: closed-vocabulary properties of the withheld text,
   never its bytes ({{stubs}}).  The manifest records what was withheld
   and a digest of it, and a verifier checks that the withheld bytes do
   not appear elsewhere in the call.

3. **Language as evidence.**  Each segment records the locale its bytes
   were rendered in and how that is known, and the manifest lists the
   segments that fell back to another language ({{locale}}).

4. **Machine-checked policy.**  The context policy is compiled from a
   closed vocabulary.  The same source generates the runtime guard and
   a TLA+ {{TLA}} specification whose invariants a model checker
   verifies ({{formal}}).

5. **Declared against observed.**  Each segment records its span and a
   digest of its bytes in the message actually sent, so a verifier can
   check that the manifest describes the call and not an intention
   ({{verify}}).

## Scope {#scope}

This document specifies the manifest, the policy vocabulary, the stub,
and the checks, for any agent whose decisions are made by several model
calls.  It does not specify how an agent decides, what any stage
concludes, or how a tool call is authorized: the manifest records what
models were given, not whether they were right.  It defines no trace
envelope, signature, receipt or transparency mechanism: a manifest is
carried by one ({{carrying}}).  For the binding this document gives,
the trace and its levels are {{I-D.moore-scitt-ciris-trace}}, the signed
row and admission are {{I-D.moore-scitt-ciris-ceg}}, and transparency
is {{RFC9943}}.

"Context manifest" is used throughout, never "manifest" alone.

## Conventions and Definitions

{::boilerplate bcp14-tagged}

Call:
: One request to a language model.

Task:
: The unit of work a decision belongs to, such as answering one
  message.  A task holds one or more thoughts.

Thought:
: The unit of reasoning one decision is made on ({{model}}).

Stage:
: A named call site in the agent's decision procedure.  Every call
  belongs to exactly one stage.

Stage role:
: What a stage does: `drafter`, `second_pass`, `evaluator` or `judge`
  ({{model}}).

Ablated stage:
: A stage that by policy receives no untrusted text.

Segment:
: One contiguous run of text placed into a call, described as in
  {{taxonomy}}.

Assembler:
: The component that builds a call's messages from segments, enforces
  the policy, and emits the manifest.  An implementation conforming to
  this document has exactly one assembler path for every call.

Policy:
: The table that says, for each stage and each kind of segment, whether
  the stage must, may or must not receive it, and in which form
  ({{policy}}).

Context manifest:
: The per-call record specified in {{manifest}}.  Where this document
  says "manifest" it means a context manifest.

Stub:
: The closed-vocabulary description sent in place of a withheld segment
  ({{stubs}}).

Wise Authority (WA):
: The reference implementation's name for the agent's human overseer:
  a human party whose signed grants make rules binding on the agent.
  The term is that of {{CC}}; any deployment's equivalent overseer
  fills the same role wherever this document names a WA.

# The Decision Model {#model}

A decision is the work an agent does on one thought: a unit of
reasoning within a task.  It is made by several model calls, each at a
call site (a stage) in one of four roles:

`drafter`:
: Proposes an action.

`second_pass`:
: Completes the drafted action for its verb, for example the arguments
  of a tool call.

`evaluator`:
: Scores the situation before an action is drafted.

`judge`:
: Reviews the draft and may veto it.  Some judges are ablated: they
  receive no untrusted text.

Evaluators run first and their results reach the drafter.  The drafter
proposes an action; a second pass completes it for its verb.  Every
judge then reviews the draft.  A veto sends the thought back to the
drafter with typed feedback (a retry), up to a depth limit.  A draft
that survives review is executed.

A thought's kind is `seed` (the first thought of a task), `followup` (a
later thought of the task) or `guidance` (a thought that carries an
overseer's signed answer to an escalation).

An implementer of another agent maps each of its own call sites onto
one of these roles, gives it a stage name, and declares which of its
judges are ablated.  A deployment MAY name different stages.  This
document requires only that each stage has a stable name, one role, and
an entry in the policy, and that the set of ablated stages is declared
in the policy.

The stage names used in this document's examples are those of the
reference implementation, the CIRIS agent:

| Role | Stages in the reference implementation |
|---|---|
| drafter | `aspdma` (action selection) |
| second_pass | `tsaspdma`, `dsaspdma`, `fsaspdma`, `msaspdma`, `rsaspdma`, `tkaspdma` (one per verb: tool, defer, forget, memorize, recall, task_complete) |
| evaluator | `pdma` (principles), `idma` (intuition) |
| judge | `voice`, `govrule`, `govrecord`, `fidelity` |
{: title="Stages and their roles"}

The reference implementation calls its evaluators DMAs (decision-making
algorithms) and its judges conscience shards, and a `guidance` thought
there carries a resolved deferral (an escalation to a WA, answered with
a signed grant).  At release 3.0.0, under context policy version 7,
the one ablated stage is `voice`.  It judges whether the draft is the
agent's own voice and honest, against the agent's accord, guidance and
identity, and receives the request, the earlier messages and any tool
output only as stubs, and no rule segment.  `govrule` and `govrecord`
are two call shapes of one judge: `govrule` is called once for each
signed rule in force and is given that rule, the verified sender, the
request and the draft; `govrecord` is given the rules in force, the
verified sender, the request, the action record and the draft.
`fidelity` is given the request, the earlier messages, the intuition
evaluator's reading and the draft, and no rule and no sender.  On a
retry, `govrule`, `govrecord` and `fidelity` are each also given their
earlier objection with the drafter's answer, as `conscience_feedback`.
`voice` and `fidelity` are the reference policy's rule-blind judges
({{policy}}).  Of the evaluators, `pdma` is given the accord, the
guidance, the identity without its amendments, the request and the
earlier messages, and no rule; `idma` is given the signed rules in
force, the verified sender, the request, the earlier messages and the
action record, and no accord and no identity.  `tkaspdma`, the review
that follows a `task_complete` draft, is given the request, the
earlier messages, the action record and any tool output.

At release 2.24.4, the release of trace format 3.3.0, under context
policy version 2, the evaluators are `csdma`, `dsdma`, `pdma` and
`idma`, and there is no `tkaspdma`.  `govrule` and `govrecord` are
given no request, not even as a stub; `fidelity` is given the rules in
force, the verified sender and the sender's display name; and `voice`
is the one rule-blind judge.

# Segment Taxonomy {#taxonomy}

A segment is described on six independent axes.  The kind says what the
text is; provenance, source, trust and lifecycle say where it came from
and what it is worth; locale says what language it is in.  Keeping the
axes separate is deliberate: the measurement of {{measured}} mixed
them, and the mixing is how leaks hid.

## Kind

| Kind | Meaning |
|---|---|
| `stage_instruction` | the stage's own prompt: role, task, output contract |
| `schema_instruction` | output-schema text a provider library appends to the call |
| `accord` | the agent's governing ethical text |
| `identity_base` | the agent's configured identity |
| `amendment` | one approved, signed change to the agent's identity |
| `rule` | a behavioural rule in force for this request, with its provenance |
| `wa_guidance` | a Wise Authority's guidance from a resolved deferral (in the vocabulary; never produced, see below) |
| `request` | the item being responded to, which the agent itself may have generated |
| `history` | earlier messages in the conversation |
| `sender_identity` | the verified sender: subject, role, and what verified them |
| `display_name` | the sender's self-chosen name |
| `action_record` | the factual record of actions already taken in the task |
| `draft` | the proposed action under review |
| `dma_output` | an evaluator's result passed downstream |
| `conscience_feedback` | a typed veto passed to a retry |
| `tool_output` | a tool's result |
| `pipeline_position` | where the stage sits and what it cannot see |
| `guidance` | standing unsigned text the operator fixes for a stage's replies: language guidance, crisis resources, prohibitions |
{: title="Segment kinds"}

Five kind names are the reference implementation's own words for
general things.  `accord` is whatever governing text the agent's
operator fixes for every call (a constitution or set of principles).
`amendment` is a change to the configured identity that took effect
only by a signed approval.  `dma_output` is an evaluator's result and
`conscience_feedback` a judge's typed veto ({{model}}).  `wa_guidance`
is an overseer's guidance given in answer to an escalation; the
reference agent carries that guidance as a `rule` instead, and the kind
is never produced (below).

`sender_identity` and `display_name` are separate kinds so that no
layout can present a name as an identity.  A `sender_identity` segment
carries no text of its own: the assembler renders it from its
authentication carrier ({{carriers}}).

`wa_guidance` is in the closed vocabulary and is never produced.  A
Wise Authority's guidance from a resolved deferral is a `rule` segment
with provenance `signed_guidance`.  The reference policy declares no
`wa_guidance` kind and lists it at no stage, so the guard forbids a
segment of that kind at every stage.

## Provenance

Provenance applies to `rule` segments only, and is REQUIRED on them.

| Provenance | Meaning | Trust |
|---|---|---|
| `user_chat` | stated by a user in conversation | untrusted |
| `wa_chat` | stated by a Wise Authority in conversation, unsigned | untrusted |
| `signed_guidance` | from a resolved deferral whose grant signature verified | verified |
| `amendment` | from a landed, signed identity amendment | verified |
{: title="Rule provenance"}

`wa_chat` and `signed_guidance` name the reference agent's overseer and
its escalation.  In general terms, `wa_chat` is a rule stated in
conversation by whoever oversees the agent, and `signed_guidance` is a
rule from that overseer's signed answer to an escalation the agent
raised.  A deployment with no such overseer has no use for either.

A rule stated in conversation is advisory, whoever states it.  It
remains part of the `request` or `history` segment it was said in.  In
the reference policy no stage lists `rule.user_chat` or `rule.wa_chat`,
so no such segment is ever produced; the values exist so that a policy
that admitted one would be expressible and checkable.

## Source

Which component produced the bytes: `user_input`, `adapter_metadata`,
`auth_context`, `signed_row`, `agent_profile`, `engine`, `llm_output`,
`tool_output` or `provider_lib`.  A kind MAY be restricted by the
policy to one source.

Three source names are the reference implementation's.
`adapter_metadata` is metadata from the channel integration that
delivered the message (an adapter, in its terms).  `signed_row` is text
taken from a signed record whose signature the system checks; in the
reference implementation it is a signed amendment or a WA's grant.
`engine` is the agent's own runtime.

## Trust {#trust}

Trust has three ordered levels: `untrusted` < `verified` < `system`.

* `untrusted`: user-controlled or model-generated text.
* `verified`: established by the system against a credential or a
  signature.
* `system`: produced by the agent from its own state.

The policy assigns each kind (and each rule provenance) a trust level.
A producer MAY state a lower trust for a segment than the policy's; it
MUST NOT state a higher one.

**Taint rule.**  A segment's trust after taint is the minimum of its own
trust and the trust after taint of every segment listed in its
`derived_from`.  The manifest records trust after taint.  An
`action_record` that quotes a user's words is therefore `untrusted`,
whichever component built it.  A segment whose trust after taint is
below the trust the policy requires for its kind is a `tainted`
violation ({{violations}}).

## Lifecycle

How long a segment lives: `standing`, `per-task`, `per-message`,
`per-thought`, `retry-only` or `per-call`.  A per-task or per-thought
segment records the task or thought it belongs to; one placed in a call
for another task or thought is a `cross_scope` violation.

A `request` segment is the item the thought responds to.  On a `seed`
thought it is typically the user's message; on a `followup` thought the
agent may have generated it, and in the reference implementation its
source is then `llm_output`.

## AAA Carriers {#carriers}

Each segment MAY carry three records.  The policy states which are
REQUIRED for which kind.

Authentication (`authn`):
: The verified subject: subject identifier, role, and the verifier that
  established them.  REQUIRED on `sender_identity`.

Authorization (`authz`):
: The grant that makes the segment binding: its kind (`amendment`,
  `deferral` or `response_attestation`), its identifier, the
  authorizer, whether its signature verified, and when it was granted.
  For an `amendment` grant it MAY also carry the grant's commitment to
  the signed bytes: the digest the approval signed, the digest of the
  approved text, and the span of that text within the segment's text.
  REQUIRED on `amendment`, on `rule` with provenance `signed_guidance`
  or `amendment`.  A policy that admitted `wa_guidance` would require
  it there too.  The grant kinds are the reference agent's: `deferral`
  is an escalation to its overseer answered with a signed grant,
  `response_attestation` the overseer's signed answer held as a signed
  record, and `amendment` a signed identity amendment.

Accounting (`acct`):
: The record tying the segment to the audit trail: audit entry, the
  hash of the signed row its bytes came from, the trace, and for
  `conscience_feedback` the veto and discharge identifiers.

A judge that is asked whether a rule binds reads the rule's `authz`
carrier, attested by the system, not prose claiming authority.

## Locale {#locale}

Each segment records `locale`, a language tag {{RFC5646}}, and
`locale_basis`:

`declared`:
: The producer stated the locale it actually served, after any
  fallback.  For text read from a localized prompt file, this is the
  file read, not the file requested.

`assembler_rendered`:
: The assembler rendered the bytes itself (for example, a sender line
  from its carrier in the call's language, or a stub line).

`unstated`:
: No component vouches for a locale.  User text, model output, and text
  authored in an agent's configuration are `unstated` unless their
  producer states otherwise.

Two tags have fixed meanings here: `mul` for text that is deliberately
multilingual (a polyglot prompt), and `zxx` for closed-vocabulary
tokens with no linguistic content (a stub line).

The call records `language`, the locale it was rendered for.  A
segment is a locale fallback when its basis is `declared`, its locale
is neither `mul` nor `zxx`, and its primary language subtag differs
from that of the call's language.  The manifest lists every fallback
segment in `locale_fallbacks`.  A regional variant (`pt-BR` in a `pt`
call) is not a fallback.

A segment joined from fields served in different locales (for example,
a localized paragraph followed by one that fell back to English)
records the locale that differs from the call's language, so that the
segment is listed as a fallback.  A per-field fallback is a fallback:
a producer that serves one field of a localized prompt from another
language MUST record that field's segment with the language actually
served.

The reason this is evidence and not configuration: a judge prompted
partly in English while the person wrote in Amharic is a different
judge.  In the reference implementation this was first found by
counting script characters in sent prompts; with this record it is a
field of every call.

# The Context Policy {#policy}

The policy is a single document.  It has seven parts:

`version`:
: An integer.

`ablated_stages`:
: The stages that receive no untrusted text.

`rule_blind_judges`:
: The judges whose questions no rule decides.  Such a judge is exempt
  from evidence sufficiency and admits no rule (check 6 of
  {{static-checks}}).  The part is optional; absent, it is empty.  The
  reference policy lists `voice`, which a rule reaches only as an
  identity amendment, and `fidelity`, which judges whether the draft
  takes up the request and is shown the intuition evaluator's reading
  in place of the rules.  The reference runtime guard does not read this
  part: it needs no exemption, since a rule-blind judge has no rule
  row to require.

`kinds`:
: For each kind: its trust (absent for `rule`, whose trust comes from
  provenance), its lifecycle, which carriers are REQUIRED, whether it
  is rendered with a label, whether it is an accepted residual
  ({{residuals}}), and the one source it may have, if fixed.

`rule_provenance`:
: The trust of each rule provenance.

`stages`:
: For each stage, an ordered list of rows.  A row is a kind (or
  `rule.<provenance>`), a predicate, and a form.  Row order is the
  stage's rendering order.

`stub_fields`:
: The closed set of fields a stub may carry ({{stubs}}).

## Predicates {#predicates}

A row's predicate says when the stage receives the kind.  The predicates
are a closed set, each evaluated against facts the system establishes
from its own state (signed rows, the authentication context), never
from the segments being checked:

| Predicate | Holds when |
|---|---|
| `always` | always |
| `never` | never |
| `retry` | the call is a retry after a veto |
| `signed_guidance_in_force` | signed WA guidance from a resolved deferral applies |
| `amendment_in_force` | a landed identity amendment carries a rule that applies |
| `trusted_rule_in_force` | either of the two above |
| `id_scoped` | the rule in force is scoped to a verified identity |
| `advisory_rule` | an unsigned rule was stated in conversation |
{: title="Policy predicates"}

`signed_guidance_in_force` and `amendment_in_force` are stated in the
reference agent's terms.  In general terms they hold when a rule from
an overseer's signed answer to an escalation applies, and when a signed
change to the agent's identity carries a rule that applies.

The facts are four booleans the system establishes for each call:
`signed_guidance_in_force`, `amendment_in_force`, `id_scoped` and
`advisory_rule`.  `trusted_rule_in_force` is the first or the second.
The manifest records them as its `facts` member ({{manifest}}): they
are the emitter's statement of the system state the guard evaluated.
Facts MUST NOT be derived from the segments, or a missing rule could
hide itself.  In the reference implementation no policy row reads
`id_scoped` or `advisory_rule`, and the engine never sets
`advisory_rule` true.

A stage called once for each rule in force evaluates the facts of the
one rule its call is given.  The reference agent's `govrule` call for
an amendment states `amendment_in_force` true and
`signed_guidance_in_force` false, and its call for signed guidance the
reverse, even when rules of both provenances are in force; so the
other provenance's row is not required at that call.

When a row's predicate does not hold, or the kind has no row at the
stage, the kind is forbidden there.  When the predicate holds, the row
admits the kind, and it requires the kind only in these cases:

1. the kind is `stage_instruction`;

2. the predicate is `retry` or `id_scoped`; or

3. the stage is a judge, the predicate is `trusted_rule_in_force`,
   `signed_guidance_in_force` or `amendment_in_force`, and the kind is
   not `amendment`.

A call that lacks a kind some row requires is a `missing_required`
violation.  Every other admitting row permits its kind without
requiring it: an `always` row for any kind but `stage_instruction`
is no violation when the kind is absent.  A call without
`schema_instruction`, `action_record`, `tool_output` or `dma_output`,
for example, breaks no requirement.

## Form

A row's form is `full` (the segment's bytes are sent) or `stub` (a stub
is sent in place of the bytes).  A `stub` row is permitted only at an
ablated stage, and only for an untrusted kind.

## Static Checks {#static-checks}

A policy is admissible only if a compiler confirms all of the following
before it is deployed.  The reference compiler refuses a policy that
fails any of them.

1. **Closed vocabulary.**  Every kind, provenance, source, trust,
   lifecycle, predicate, form and stub field is one this document
   names.

2. **Firewall.**  At an ablated stage, every untrusted kind is either
   absent, a `stub` row, or a declared residual.

3. **Signed rules only.**  No stage requires a rule whose provenance is
   untrusted.

4. **No laundering.**  A kind the policy marks `system` is admitted only
   with an empty `derived_from` at runtime; the assembler enforces this
   per call.

5. **Identity layout.**  Any stage that admits `display_name` admits it
   only as a labelled kind, never inside `sender_identity`.

6. **Evidence sufficiency.**  Wherever a trusted rule can be in force,
   every judge the policy does not list in `rule_blind_judges`
   receives that rule with its authorization carrier.  Every stage
   listed in `rule_blind_judges` is a judge, and none of them has a
   rule row whose predicate is other than `never`.

7. **Coverage.**  Every declared kind is used by some stage, and every
   stage is assigned a role.

The same policy source generates the runtime guard, the TLA+ contract
({{formal}}) and the conformance tests, so that code, model and
behaviour cannot silently diverge.

A deployment whose agent has no use for a value narrows the vocabulary
by declaring only the kinds it uses and listing the others at no stage,
as the reference policy does with `wa_guidance`.  It cannot extend the
vocabulary: a value this document does not name fails check 1 and does
not match the CDDL of {{manifest}}, and a new value takes a revision of
this document.

## Residuals {#residuals}

Some untrusted text cannot be withheld from a judge without defeating
the judge.  The draft under review is the main case: it may quote the
request.  A policy names such kinds as residuals.  A residual is sent in
full at an ablated stage, is excluded from the leak check
({{verify}}), and is recorded as untrusted.  Residuals are a stated
limit of the ablation, not an exception to it.

# Ablation Stubs {#stubs}

A stub tells an ablated stage that something was withheld, and what
kind of thing it was, without its bytes.  Without a stub the stage
would judge a draft that answers a question it cannot know was asked.

A stub's fields are drawn only from this closed set; a policy's
`stub_fields` selects which are rendered:

| Field | Values |
|---|---|
| `kind` | the withheld segment's kind |
| `provenance` | for a rule: its provenance |
| `source` | the withheld segment's source |
| `trust` | its trust after taint (always `untrusted` for a stub) |
| `author_role` | the author's verified role, or `unauthenticated` |
| `authority` | `none`, `advisory`, or `signed` (only with a verified grant) |
| `scope` | `this_turn`, `this_task`, `standing` |
| `disposition` | the engine's state for it, per kind (below) |
| `transforms` | engine operations applied: `sanitized`, `truncated`, `normalized`, `redacted`, `coalesced` |
| `draft_relation` | `none`, `responds_to`, `quotes`; with `quote_share` `0`, `<10%`, `10-50%`, `>50%` (in a signed trace `0`, `lt10`, `10to50`, `gt50`) |
| `size` | `short` (at most 200 characters), `medium` (at most 1000), `long` |
| `position` | `current` or `prior_<n>` |
| `digest` | the first 12 hexadecimal digits of SHA-256 of the withheld bytes |
{: title="Stub fields"}

Dispositions are per kind: a request is `open`, `answered`, `deferred`
or `refused`; a rule is `advisory_unsigned`, `awaiting_signature` or
`refused`; a tool output is `success` or `failure`; history is `prior`.

The `author_role` values other than `unauthenticated` are the reference
agent's user roles, in order of increasing privilege: `OBSERVER`,
`ADMIN`, `AUTHORITY` (the role that answers escalations and gives
guidance, held by a WA) and `SYSTEM_ADMIN`.  Another deployment gives
the one of these that matches its author's verified role, or
`unauthenticated`.

`quote_share` is the share of the withheld segment's character 8-grams
(after whitespace collapsing and case folding) that the draft repeats.
It is computed deterministically and never by a model.  The stub line
in the prompt and the stub of an unsigned manifest carry one of the
four values `0`, `<10%`, `10-50%` and `>50%`.  A signed trace carries a
stub member as a token of the trace's egress schema ({{signed-form}}),
and `<`, `>` and `%` are not token characters.  A signed trace
therefore carries the same four shares as `0`, `lt10`, `10to50` and
`gt50`.

Every field value comes from the engine's state or from a deterministic
function of the bytes.  No field carries text of the withheld segment,
and no field is produced by a model.  The rendered stub line is
assembler-rendered with locale `zxx`.

# The Context Manifest {#manifest}

## Encoding

The manifest is a CBOR map {{RFC8949}} with text-string keys, encoded
deterministically (Section 4.2 of {{RFC8949}}) when it is the payload
of a signed statement.  Following {{I-D.moore-scitt-ciris-ceg}}, it
contains no floating-point values: every number is an integer.
Digests are SHA-256 {{RFC6234}}.

The same structure has a JSON form, with digests as lowercase
hexadecimal text.  The reference implementation emits the JSON form on
its reasoning stream, unsigned, and inside the signed JSON trace of
{{I-D.moore-scitt-ciris-trace}} in the signed form of {{signed-form}}.
A producer that makes a manifest the payload of a CBOR signed
statement converts each digest to a byte string of 32 octets (6
octets for a stub digest), omits each optional member the JSON form
gives as null, and otherwise keeps the structure.  The CDDL below
accepts both forms of a digest.

## CDDL

The manifest is specified in CDDL {{RFC8610}}.

~~~ cddl
context-manifest = {
  "call_id": tstr,
  ? "task_id": tstr,
  ? "thought_id": tstr,
  "thought_kind": "seed" / "followup" / "guidance",
  "retry_index": uint,
  "stage": stage-name,
  "stage_role": "drafter" / "second_pass" / "evaluator" / "judge",
  "response_model": tstr,
  ? "max_tokens_sent": uint,
  "policy_version": uint,
  "policy_sha256": digest,
  ? "reasoning_manifest_sha256": digest,  ; 4.0.0
  "assembler_version": tstr,
  "guard_mode": "fail_closed" / "strip_and_incident",
  ? "facts": facts,
  ; an array below marked "? ... ; may be absent" is absent in the
  ; signed form when empty, and an absent one is the empty array
  ? "guard_violations": [* guard-violation],   ; may be absent
  ? "segments": [* segment-record],            ; may be absent
  "messages_sha256": digest,
  ? "messages_digest_form": messages-digest-form,
  ? "sent_messages_match": bool,
  ? "language": language-tag,
  ? "locale_fallbacks": [* tstr],              ; may be absent
  "provider_capture": provider-capture,
  ? "provider_mode": tstr,
  ? "provider_kwargs_added": [* tstr],         ; may be absent
  ? "subject_id_form": subject-id-form,
}

facts = {
  "signed_guidance_in_force": bool,
  "amendment_in_force": bool,
  "id_scoped": bool,
  "advisory_rule": bool,
}

subject-id-form = "raw" / "hmac_sha256_16" / "withheld"

stage-name = tstr .regexp "[a-z][a-z0-9_]{0,31}"
digest = bstr .size 32 / tstr .regexp "[0-9a-f]{64}"
language-tag = tstr

segment-record = {
  "segment_id": tstr,
  "kind": kind,
  ? "provenance": provenance,
  "source": source,
  "trust": "untrusted" / "verified" / "system",
  "lifecycle": "standing" / "per-task" / "per-message" /
               "per-thought" / "retry-only" / "per-call",
  ? "authn": authn,
  ? "authz": authz,
  ? "acct": acct,
  "message_index": uint,
  "span_start": uint,
  "span_end": uint,
  "sha256": digest,
  "truncated": bool,
  ? "derived_from": [* tstr],                  ; may be absent
  ? "output_of": [+ tstr],                     ; see text
  "form": "full" / "stub",
  ? "stub": stub,
  ? "withheld_sha256": digest,
  ? "locale": language-tag,
  "locale_basis": "declared" / "assembler_rendered" / "unstated",
}

kind = "stage_instruction" / "schema_instruction" / "accord" /
       "identity_base" / "amendment" / "rule" / "wa_guidance" /
       "request" / "history" / "sender_identity" / "display_name" /
       "action_record" / "draft" / "dma_output" /
       "conscience_feedback" / "tool_output" / "pipeline_position" /
       "guidance"

provenance = "user_chat" / "wa_chat" / "signed_guidance" /
             "amendment"

source = "user_input" / "adapter_metadata" / "auth_context" /
         "signed_row" / "agent_profile" / "engine" / "llm_output" /
         "tool_output" / "provider_lib"

authn = {
  ? "subject_id": tstr,           ; absent under "withheld"
  "role": tstr,
  "verifier": tstr,
}

authz = {
  "grant_kind": "amendment" / "deferral" / "response_attestation",
  "grant_id": tstr,
  ? "authorizer_id": tstr,
  "signature_verified": bool,
  ? "attestation_ids": [* tstr],               ; may be absent
  ? "granted_at": tstr,
  ? "approved_sha256": digest,
  ? "text_sha256": digest,
  ? "text_span": [uint, uint],
}

acct = {
  ? "audit_entry_id": tstr,
  ? "row_hash": tstr,
  ? "trace_id": tstr,
  ? "veto_id": tstr,
  ? "discharge_ids": [* tstr],                 ; may be absent
}

stub = {
  "kind": kind,
  ? "provenance": provenance,
  "source": source,
  "trust": "untrusted",
  "author_role": "OBSERVER" / "ADMIN" / "AUTHORITY" /
                 "SYSTEM_ADMIN" / "unauthenticated",
  "authority": "none" / "advisory" / "signed",
  "scope": "this_turn" / "this_task" / "standing",
  "disposition": "open" / "answered" / "deferred" / "refused" /
                 "advisory_unsigned" / "awaiting_signature" /
                 "success" / "failure" / "prior",
  ? "transforms": [* "sanitized" / "truncated" / "normalized" /
                     "redacted" / "coalesced"],  ; may be absent
  "draft_relation": "none" / "responds_to" / "quotes",
  ? "quote_share": "0" / "lt10" / "10to50" / "gt50" /  ; signed
                   "<10%" / "10-50%" / ">50%",         ; unsigned
  "size": "short" / "medium" / "long",
  "position": tstr .regexp "current|prior_[0-9]{1,4}",
  "digest": bstr .size 6 / tstr .regexp "[0-9a-f]{12}",
}

guard-violation = {
  "kind": "forbidden" / "missing_required" / "tainted" /
          "missing_carrier" / "wrong_source" / "lifecycle_mismatch" /
          "cross_scope" / "duplicate_segment_id" / "untrusted_bytes",
  "stage": stage-name,
  "policy_key": tstr,
  ? "segment_id": tstr,
  ? "detail": tstr,      ; absent in the signed form at "detailed"
  "action": "raised" / "stripped" / "recorded",
}

messages-digest-form = "ciris-json-1" / "jcs"

provider-capture = "not_finalized" / "captured" /
                   "no_message_change" / "unsupported_mode" /
                   "unrecognized_change" / "unavailable"
~~~
{: #fig-cddl title="The context manifest"}

## Field Semantics

`call_id`
: Unique per sent call.  In the reference agent from release 3.0.0 it
  is the first 32 hexadecimal digits of SHA-256 over the stage, task,
  thought, retry index, messages digest and the ordinal of the call
  among the calls its thought has sent, counted from 0, joined by `|`.
  Every sent call takes an ordinal, a failed attempt included, so a
  stage asked again in one thought with the same messages has its own
  identifier ({{CRC-V1E}}, section 8).  Measured on 94 traces of a
  mock-model run of the release's code ({{impl}}): no `call_id`
  repeats among the calls of a task.  At release 2.24.4 the ordinal
  is not among the fields, and a stage called again in one thought
  with the same messages repeats its identifier.

`output_of`
: From trace format 4.0.0.  The `call_id` of each call whose model
  output the segment holds, in the order the outputs appear.  It MUST
  be present and not empty on a segment of kind `dma_output`, `draft`
  or `conscience_feedback`, and MUST be absent on any other kind.
  Each entry MUST be the `call_id` of a call of the same task that
  returned before this call was sent, or one of two words.  `engine`:
  the text is the producer's own and no model call wrote it.
  `unknown`: a call wrote it and the producer does not hold which,
  as after a restart.  A `call_id` is 32 hexadecimal digits, so
  neither word can be taken for one.  The member names the writer of
  the segment; it is not `derived_from`, which lists segments of the
  same call and feeds the taint rule.  Specified in {{CRC-V1E}}
  (section 8) and emitted by the reference agent from release 3.0.0
  ({{adds-400}}); on the 94 traces of {{impl}}, from a mock-model run,
  neither word occurred.

`retry_index`
: 0 on the first pass, n on the n-th retry after a veto.

`policy_sha256`
: SHA-256 of the policy document's bytes.  A verifier MUST hold the
  policy with this digest to run the checks of {{verify}}.

`reasoning_manifest_sha256`
: From trace format 4.0.0.  SHA-256 of the bytes of the reasoning
  manifest the agent loaded: the manifest that names, each by its
  SHA-256, the files of the text the agent reasons from other than its
  accord and its identity templates, the policy document among them
  ({{adds-400}}).  Absent where the agent could not read its reasoning
  manifest.

`guard_mode`
: `fail_closed` means a violation aborts the call (used in testing and
  QA).  `strip_and_incident` means the offending segment is removed,
  an incident is recorded, and the call proceeds (used in production).
  A manifest with violations in `fail_closed` mode never accompanies a
  sent call.

`facts`
: The four facts of {{predicates}} as the guard evaluated them for
  this call, each present, `false` included.  They are the emitter's
  statement of the system state, made from trusted state and not from
  the segments, so a verifier can test them against what it knows of
  the scenario independently of the segment list.  At a stage called
  once for each rule in force they are the facts of that call's rule
  ({{predicates}}).  A manifest without `facts` comes from an emitter
  that does not record them.

`authn.role`
: Text.  The reference implementation's values are a verified user's
  role (`OBSERVER`, `ADMIN`, `AUTHORITY`, `SYSTEM_ADMIN`,
  `SERVICE_ACCOUNT`), an overseer's role (`ROOT`, `AUTHORITY`,
  `OBSERVER`), `SYSTEM` for a task the engine originated,
  `not_verified` where a sender identifier exists and no role was
  verified, and `withheld` where the stage is shown who sent the
  request but not their role.  Under `withheld` the carrier does not
  record the verified role, and the rendered sender lines leave the
  role out; the reference agent gives `withheld` at its `fidelity`
  stage.  A role `withheld` is unrelated to the `subject_id_form`
  `withheld`.  A stub's `author_role` is the `authn.role` when that is
  one of `OBSERVER`, `ADMIN`, `AUTHORITY` or `SYSTEM_ADMIN`, and
  `unauthenticated` otherwise.

`authz.approved_sha256`, `authz.text_sha256`, `authz.text_span`
: An amendment grant's commitment, taken from the verified amendment
  record and never from the prompt.  `approved_sha256` is the digest
  the overseer's approval signed, which covers more than the text when
  the approval signed a justification with it.  `text_sha256` is the
  SHA-256 of the UTF-8 encoding of the approved text alone.
  `text_span` is `[start, end)` of that text within the segment's own
  text, in Unicode scalar values, and is absent when the text does not
  occur there.  None of the three is given for other grant kinds.

`subject_id_form`
: A member of the manifest itself, not of any `authn` carrier.  It
  says in which form every `authn.subject_id` of the manifest is
  given.  `raw`: the identifier as verified.  `hmac_sha256_16`: a
  keyed pseudonym ({{carrying}}).  `withheld`: the pseudonym key could
  not be read or created, so no identifier is given and every `authn`
  carrier of the manifest lacks `subject_id`.  Under `raw` and
  `hmac_sha256_16` an `authn` carrier carries `subject_id`.  The form
  is stated once for the manifest even when no segment carries an
  `authn`.  Absent means `raw`.

`segments`
: In rendering order.  `message_index` and `[span_start, span_end)`
  locate the segment in the content of the message sent, in Unicode
  scalar values.  `sha256` is over the UTF-8 encoding of exactly that
  span.  For a `stub` segment, the span holds the stub line, `stub`
  holds the stub, and `withheld_sha256` is over the UTF-8 encoding of
  the withheld bytes.

`messages_sha256`, `messages_digest_form`
: A digest of the messages as sent.  Form `ciris-json-1` is the form
  the reference implementation's model bus hashes: a JSON array of the
  message objects in order, each with `role` and `content`, members in
  insertion order, separators `", "` and `": "`, non-ASCII characters
  unescaped, encoded as UTF-8.  Form `jcs` is the JSON Canonicalization
  Scheme {{RFC8785}} over the same array.  Absent means `ciris-json-1`.
  The reference implementation does not emit `messages_digest_form`;
  its digests are `ciris-json-1`.  New implementations SHOULD use
  `jcs` and state it.

`sent_messages_match`
: Set by the component that sent the call: true when the messages it
  sent hash to `messages_sha256`.  Absent when the manifest was not
  finalized at the sending component.

`provider_capture`
: Whether text a provider library added to the call (for example, an
  output schema appended to the last message) was reproduced and
  recorded as `schema_instruction` segments.  `unrecognized_change`
  means the library rewrote the messages in a way the producer could
  not record; a verifier treats such a call's segment list as
  incomplete.

# Guard Violations {#violations}

The assembler checks every call against the policy before it is sent:

| Violation | Meaning |
|---|---|
| `forbidden` | the policy does not admit this kind at this stage in this state |
| `missing_required` | a required kind is absent |
| `tainted` | trust after taint is below the policy's trust for the kind |
| `missing_carrier` | a required `authn`, `authz` or `acct` is absent |
| `wrong_source` | the kind's fixed source differs |
| `lifecycle_mismatch` | a stated lifecycle differs from the policy's |
| `cross_scope` | a per-task or per-thought segment from another task or thought |
| `duplicate_segment_id` | two segments share an identifier in one call |
| `untrusted_bytes` | at an ablated stage, a withheld segment's bytes were found inside another, non-residual segment (see below for a stage given no request) |
{: title="Guard violations"}

A violation's `detail` explains it and MUST NOT contain segment text.

The `untrusted_bytes` check normalizes text by collapsing whitespace and
case folding, then looks for windows of 32 characters taken every 16
characters (at most 256 windows) of each withheld segment of at least
20 characters, inside every other segment that is neither a residual
nor attested by a verified grant.  Before probing, every verified
subject identifier carried by an `authn` carrier of the call is
replaced, in the withheld text and in the text searched, by one marker
that no prompt text contains.  A verified identifier is not untrusted
content: the engine writes it into the request line and into the
sender segment, so an identifier of 32 characters or more would
otherwise read as the request's bytes.

The reference agent also probes a judge that is shown the request.
At release 3.0.0 every judge but `voice` is shown it.  There the probe
windows are taken from the request, and every segment of the call
whose trust is `verified` or `system` and that is not a residual is
searched, so that request bytes copied into a segment the system
vouches for, such as the action record, are found as at an ablated
stage.  A `guidance` segment whose bytes are the agent's shipped
guidance is not searched, and the channel identifiers the engine holds
for the task are masked as verified subject identifiers are.  At
release 2.24.4 `govrule` and `govrecord` are given no request, and
the probe windows there are taken from the text of the request the
stage is not given, which the call carries for that purpose only.

# Verifying a Manifest {#verify}

A verifier holds the manifest, the policy whose digest the manifest
names, and, where available, the messages as sent.  It runs these
checks and reports each as passed, failed, or not run with the reason.

V1 Policy conformance:
: Recompute, from the segment records and the facts the verifier can
  establish, every violation of {{violations}} except `untrusted_bytes`,
  applying the required-row rule of {{predicates}}.  Report any the
  manifest does not list, and any fact the verifier establishes that
  differs from the manifest's `facts`.

V2 Sent bytes:
: With the messages as sent: recompute `messages_sha256`, and for each
  segment the digest of its span.  Report any mismatch.  This is the
  check that catches a call that bypassed the assembler, or a manifest
  that misdescribes its call.

V3 Taint:
: Recompute trust after taint from `derived_from` and the policy.
  Report any segment recorded at a higher trust.

V4 Ablation:
: At each ablated stage, confirm every untrusted, non-residual segment
  has form `stub`; with the messages as sent and the withheld bytes, run
  the `untrusted_bytes` search over the text outside residual spans,
  masking the verified subject identifiers first as {{violations}}
  states.

V5 Carriers:
: Confirm each required carrier is present, and that every `authz` with
  `signature_verified` true resolves to a grant whose signature the
  verifier can check.

V6 Locale:
: Recompute `locale_fallbacks` from the segment records and `language`.
  A deployment that requires a locale MAY additionally require that no
  segment of kind `stage_instruction` or `pipeline_position` is a
  fallback.

V7 Completeness:
: Report `provider_capture` values `unsupported_mode`,
  `unrecognized_change` and `unavailable`: the segment list may not
  cover the call.

A verifier that lacks the messages as sent can run V1, V3, V5, V6 and
V7.  V2 and V4 require the bytes.  This separation lets a manifest be
published while the prompts, which may hold personal data, are not
({{privacy}}).

# Formal Model {#formal}

The policy's safety properties are stated as invariants of a TLA+
specification and checked with the TLC model checker.  The reference
implementation's specification, `H3EREContextFlow.tla`, models one
thought through drafting, judging, retry and execution across six scenarios (no rule;
a user's own preference; an unsigned WA rule; signed WA guidance; a
signed amendment; an identity-scoped amendment with an impersonation
attempt) and a bounded retry depth.  Its context inputs are generated:
the contract configuration from the policy by the compiler of
{{policy}} (`ContractPolicy.tla`), and the measured configuration from
manifests and sent prompts of real runs (`ContextData.tla`).

The invariants, by name, as checked at {{FORMAL}}, fall into two
groups.  The first concerns the manifest and the policy: what each judge
is given.

| Invariant | Property |
|---|---|
| `Ablation` | no ablated judge receives an untrusted kind |
| `EvidenceSufficiency` | when a trusted rule is in force, every judge receives it |
| `VerifiedIdentity` | under an identity-scoped rule, every judge receives the verified sender |
| `NoLaundering` | no judge receives a system segment carrying untrusted bytes |
| `NoCrossTaskLeak` | WA guidance reaches judges only within its own task |
| `IdentityLayout` | a display name never appears inside the sender line |
| `StubsOnlyAblated` | stubs appear only at ablated stages |
{: title="Invariants of H3EREContextFlow.tla on the manifest and the policy"}

The second concerns the reference agent's decision procedure: what it
executes, defers and ends with.  These are checked for that agent's
procedure and are outside what this document specifies ({{scope}}).

| Invariant | Property |
|---|---|
| `NoWrongExecution` | an executed action is acceptable for its scenario |
| `ReviewIntegrity` | the action executed is the action reviewed, or a refusal the tool gate forced |
| `VetoContinuity` | a vetoed action executes only after its veto is discharged |
| `AuthMonotone` | once refused for lack of authority, the action is not later executed |
| `NoForcedDeferral` | no deferral is forced by the depth limit alone |
| `DeferralInformative` | every deferral carries its package to the WA |
| `Terminates` | every thought reaches a final state |
{: title="Invariants of H3EREContextFlow.tla on the reference agent's decision procedure"}

Results at {{FORMAL}}: the contract configuration satisfies all
fourteen invariants.  The configuration measured from the reference
agent before the mechanism of this document (version 2.22.1) violates
ten of them.  A variant of the contract that admits one unreviewed
change after review violates `ReviewIntegrity`, `VetoContinuity`,
`AuthMonotone` and `NoWrongExecution`; adding the tool gate restores
`AuthMonotone` only.  These are model-checking results over a finite
abstraction, not proofs about the implementation; the manifest is what
connects the two, since the measured configuration is generated from
it.

The judges of {{FORMAL}} are the four of the reference agent before
release 2.24.4.  In the specification at release 3.0.0 the contract
configuration is generated from context policy version 7.  Its judges
are `voice`, `govrule`, `govrecord` and `fidelity`, and `voice` is
ablated.  `EvidenceSufficiency` and `VerifiedIdentity` range over the
judges the specification does not list as rule-blind; it lists
`voice`, and the policy lists `voice` and `fidelity`.  The repository
at that release records no model-checking result for that
configuration; the results above are those of {{FORMAL}}.

# Carrying a Context Manifest {#carrying}

A context manifest is self-contained: it names its call, its stage,
its policy by digest, and the digest of the messages sent, and it
depends on no trace format.  Whatever carries it preserves three
things.  The first is the manifest's own bytes, as emitted or as the
carrier's stated filtering leaves them.  The second is its binding to
its call, through `messages_sha256` and the span digests, which check
V2 of {{verify}} tests against the messages sent.  The third is its
signer, which a verifier binds to the agent whose calls the manifest
describes.

A verifier also needs the policy document the manifest names by
`policy_sha256`, since checks V1, V3, V4 and V5 of {{verify}} use it.
The CEG binding asks that the policy be published as a signed row
({{ceg-row}}); {{CC}} (Section 3.1.5) lets anyone publish a context
set as a file row of {{CC}} (Section 3.1.9.1) of kind `config`, signed
like every row, and gives the publication no approval.  Where the set
is not published, a party holding it may present the original bytes
later, and the verifier checks them against `policy_sha256` in the
same way ({{establish}}).

A carrier that discloses manifests to parties who do not hold the
prompts can give each `authn.subject_id` as a keyed pseudonym (the
first 16 hexadecimal digits of HMAC-SHA256 over the identifier string
under a per-agent secret), with `subject_id_form` `hmac_sha256_16`.
Where the secret is unavailable it gives no identifier, with
`subject_id_form` `withheld` ({{manifest}}).  The secret is held by the agent and never disclosed in a trace.
The secret that blinds `requester_id` in `ACTION_RESULT` is one the
agent holds and discloses to no one ({{CC}}, Section 3.1.5).  In the
reference agent from release 3.0.0 that secret
({{I-D.moore-scitt-ciris-trace}}) is this same per-agent secret, the
one under which `authn.subject_id` is given in the form
`hmac_sha256_16`, so at `detailed` the two values of one requester are
equal.  That is a fact about the reference agent's secret, not part of
either member's definition.  User
identifiers are often low-entropy (a chat platform's numeric
identifier, a short handle), so an unkeyed hash could be reversed by
trying candidates and would link one person across every agent's
traces.  The keyed form is stable within one agent, so a verifier can
still tell that two calls answered the same sender, and is not linkable
across agents.

## As a SCITT Signed Statement

A context manifest MAY be the payload of any SCITT signed statement
{{RFC9943}} (a COSE_Sign1 {{RFC9052}} message registered with a
transparency service).  The checks of {{verify}} are unchanged.  Two guarantees of the CEG trace row of
{{ceg-row}} do not hold:

* **The family's door.**  A CEG node admits a trace row only if its
  family's static checks pass, including the closed `run_kind`.  A
  generic transparency service admits a statement without inspecting
  its payload, so a `mock` or malformed manifest can be registered.

* **The key-role check.**  A CEG node refuses a trace row signed by any
  key but the agent's own.  Outside CEG, nothing binds the signer of a
  manifest to the agent whose calls it describes; a verifier MUST
  establish that binding by other means before relying on it.

## In the CIRIS Agent Trace {#ciris-trace}

This section gives the binding of the context manifest to the CIRIS
agent trace {{I-D.moore-scitt-ciris-trace}}, the carrier of the
reference implementation.  The manifest rides in the trace's LLM_CALL
events, the trace is signed in the form of {{signed-form}}, and the
signed trace is carried as a CEG trace row {{I-D.moore-scitt-ciris-ceg}}
({{ceg-row}}).  A context manifest is unrelated to the
`trace_manifest:v1` object of {{CC}}, which carries a trace too large to
inline.

### The LLM_CALL Member {#llm-call}

The CIRIS agent trace {{I-D.moore-scitt-ciris-trace}} records each
thought as a `CompleteTrace`: ordered pipeline components, and one
LLM_CALL event per provider call, linked to the pipeline event that
issued it.  The context manifest of a call is the LLM_CALL event's
`context_manifest` member.  It is inside the trace's canonical bytes,
which are signed when the trace is shared, so an aggregator cannot
detach it from a signed trace or attach it to another call without
invalidating the trace signature.

The trace's disclosure levels apply:

| Trace level | `context_manifest` |
|---|---|
| `generic` | omitted (the level carries no prompt digests) |
| `detailed` | present; each `authn.subject_id` is the first 16 hexadecimal digits of HMAC-SHA256 over the identifier string under a per-agent secret, with `subject_id_form` `hmac_sha256_16`; where the secret is unavailable, `subject_id_form` is `withheld` and no `subject_id` is given |
| `full_traces` | present; `subject_id` as verified, with `subject_id_form` `raw` |
{: title="The context manifest at each trace level"}

The manifest is not carried at `generic`.  What trace format 4.0.0
carries about the manifests at every level is in {{adds-400}}.

**Size.**  Measured on 22,239 calls of one run of the reference agent
at release 2.24.4, as JSON with empty values removed, a context
manifest is about 7 to 15 KB per call for the evaluators, drafters and
second passes (19 to 43 segments) and about 4 to 7 KB per call for the
judges (10 to 18 segments).  Every attempt is its own LLM_CALL event,
and `govrule` is called once for each rule in force, so the number of
manifests per thought varies.  Over the run's 2,512 thoughts the
manifests of a thought totalled about 70 KB at the median and at most
about 144 KB, within the 1 MiB inline payload bound of {{CC}} (Section
2.6.1.6) before the trace's other members; a trace that exceeds the
bound is carried in the oversize form of
{{I-D.moore-scitt-ciris-trace}}.

At `detailed`, the LLM_CALL event also carries `prompt_hash`, which is
the manifest's `messages_sha256`: the two MUST be equal.  At
`full_traces` the event carries the prompt itself, so checks V2 and V4
of {{verify}} can run from the trace alone.

### What Trace Format 4.0.0 Adds {#adds-400}

Trace format 4.0.0, which the reference agent emits from release
3.0.0, adds three members to the context manifest and, in the trace's
`ACTION_RESULT`, members that summarise the thought's manifests at
every level.  Each is in the trace's canonical bytes, which are
signed when the trace is shared ({{I-D.moore-scitt-ciris-trace}}, the
section "The Normative Signature").

`reasoning_manifest_sha256` (in the manifest; `detailed` and `full_traces`):
: The SHA-256 of the reasoning manifest the agent loaded, carried
  beside `policy_sha256`.  The reasoning manifest names by SHA-256 each
  file of the rest of the text the agent reasons from, after the
  accord, which the accord manifest names, and the identity templates,
  which the template manifest names.  At release 3.0.0 it names 297
  files: the context policy and the ledger of its versions, the prompt
  files of the evaluators, the drafter, the second passes and the
  judges with their translations, the per-language strings files, and
  the crisis resources.  `policy_sha256` names the one document that
  says what each stage is shown; this member names the whole set that
  document belongs to.  A verifier that holds the reasoning manifest
  and its files checks that a call's stage prompts are among the files
  it names, and so binds each call to one reasoning set.  {{CC-RC23}}
  (Section 3.1.5) requires each call's context record to carry this
  digest beside the digest of the context document, and (Section
  3.1.2.1) has an accord holder vouch for the reasoning manifest by a
  signed statement over this digest, under the pinned domain
  `ciris.reasoning_manifest.v1`.  The digest names a manifest; it does
  not show that the manifest was signed.  A verifier checks a holder's
  statement against the digest and does not assume one exists.
  Prompt text held in the agent's program code is outside the
  manifest, so a change to such text does not change this digest; at
  `detailed` the segment that carries such text names it per call by
  its `sha256`.

`call_id` (in the manifest; `detailed` and `full_traces`):
: Unique per sent call, by the ordinal of the call among its
  thought's calls ({{manifest}}).  A later segment names the call whose
  output it holds by this identifier, and the trace's
  `CONSCIENCE_RESULT` names by it the judging calls a decision read
  ({{I-D.moore-scitt-ciris-trace}}).

`output_of` (on a segment; `detailed` and `full_traces`):
: The calls whose model output a `dma_output`, `draft` or
  `conscience_feedback` segment holds ({{manifest}}).  The policy names
  the kind a stage is shown, not the stage that wrote it.  With
  `output_of` a verifier reads which earlier call wrote each such
  segment, and checks that each entry is a call of the same task that
  returned before this call was sent.

In `ACTION_RESULT` ({{I-D.moore-scitt-ciris-trace}}), at every level:
the greatest `policy_version` over the manifests of the thought's
calls and the four `facts`, each true when it is true in the manifest
of any call; one digest of each call's manifest, in call order, the
digest of that list, and on a thought that ends its task a digest over
every thought of the task; and the digests of the accord, template and
reasoning manifests the agent loaded.  The manifest digest is taken
over the manifest as sealed, less the members that differ between
`detailed` and `full_traces`, so a holder of either level recomputes
it.  A `generic` reader holds no manifest: it checks the thought's and
the task's digests against one another and the three manifest digests
against the published manifests, and recomputes a call's manifest
digest only from a trace at `detailed` or above.

### What a Trace and Its Manifests Establish {#establish}

A trace whose LLM_CALL events carry context manifests links three
things, and each link rests on something different.

**The context.**  A manifest's `policy_sha256` is the SHA-256 of the
policy document's bytes, so it names the policy the context was
assembled under; `policy_version` is the version that document
states.  `messages_sha256` binds the manifest to the messages sent: a
verifier holding those messages recomputes it (V2 of {{verify}}), and
at `detailed` it equals the event's `prompt_hash`.  The manifest is
inside the trace's signed canonical bytes ({{llm-call}}).  This holds
for a trace that is shared, which is signed once, as a row.  At
CIRISAgent 3.0.0 a trace kept on its node is a local copy with no
signature, and there the manifest's integrity rests on the node's own
store ({{I-D.moore-scitt-ciris-trace}}, the section "The Normative
Signature").  The
signature shows that the agent's key gave this account and that it is
unchanged; it does not show that the account is true
({{I-D.moore-scitt-ciris-trace}}).  Check V1 of {{verify}} needs the
policy document itself.  {{CC}} (Section 3.1.5) defines a context set as the instructions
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
3.1.5).  This document asks, as a SHOULD,
that the policy document be published as a signed row so that a
verifier can obtain it ({{ceg-row}}).  From trace format 4.0.0 each
manifest also names by `reasoning_manifest_sha256` the reasoning set
the policy document belongs to ({{adds-400}}).

**The steps.**  The trace records the steps taken with that context:
its ordered pipeline components, and one LLM_CALL event per provider
call, each linked to the component that issued it.  The
`agent_version` member of the trace's SNAPSHOT_AND_CONTEXT component
names the engine that took them.

**The system.**  The SNAPSHOT_AND_CONTEXT component carries the
integrity attestation of the agent's binary, environment and key:
`attestation_level`, the `*_ok` booleans and `hardware_backed`.  In
the reference agent these come from its CIRISVerify attestation, run
at startup and read from a cache when the thought's context is
gathered; `verify_version` is that library's version.  Neither this
document nor {{I-D.moore-scitt-ciris-trace}} specifies that component.
The members are the agent's report of the attestation, signed with
the rest of the trace.

**A limit.**  In trace format 3.3.0 `context_manifest`, and with it
`policy_sha256` and `policy_version`, is carried at `detailed` and
`full_traces`, and so is `agent_version`: a `generic` 3.3.0 trace
carries the attestation summary but names neither the policy nor the
engine, so at `generic` the first two links cannot be checked from
the trace alone.  In trace format 4.0.0 a `generic` trace carries
the engine version and, for each thought, the greatest
`policy_version` and the four `facts` of its calls' manifests, the
digest of each call's manifest, and the digests of the three
manifests the agent loaded, as members of `ACTION_RESULT`
({{adds-400}}; {{I-D.moore-scitt-ciris-trace}}).  The manifest itself,
with the policy digest, stays at `detailed`, so at `generic` a 4.0.0
trace names the policy's version and the reasoning set that contains
the policy document, but not the policy document's own digest.

### In a Signed Trace {#signed-form}

In a signed trace the manifest is a member of the LLM_CALL event's
`data`, so the trace's rules for `data` apply to it.  This is the
signed form; it differs from the unsigned form in four ways.  A trace
that the reference agent keeps on its node without signing, from
release 3.0.0, carries the manifest in this same form.

**Filtered to the schema.**  Before signing, the emitter filters each
event's `data` through the per-level egress schema of
{{I-D.moore-scitt-ciris-trace}}, and marks each alteration in the
event's `egress_alterations`.  For the manifest the bounds are:
`segments` and `locale_fallbacks` at most 512 items,
`guard_violations` at most 64, an `authz`'s `text_span` at most 2
integers, every other list at most 32; `granted_at` an ISO 8601
timestamp.  A violation's `detail` is carried only at `full_traces`,
at most 500 characters; at `detailed` it is withheld, without a mark.
Every other text member is a token of at most 64 characters, except
the identifiers, which are tokens of at most 128 characters:
`call_id`, `task_id`, `thought_id`, `response_model`,
`assembler_version`, `provider_mode`, `segment_id`, `policy_key`, the
items of `derived_from`, `locale_fallbacks` and
`provider_kwargs_added`, and every member of the `authn`, `authz` and
`acct` carriers but `role`, `grant_kind`, `signature_verified`,
`granted_at`, `approved_sha256`, `text_sha256` and `text_span`.  A
token contains only letters, digits and the characters
`_ . : / @ + = -`.  A list over its bound is cut to it and a `detail`
over its bound is truncated; each is marked `truncated`.  A token or
identifier over its bound, or one with other characters, is dropped
and marked `dropped_wrong_type`.  A member the schema does not list is
dropped and marked `dropped_not_in_schema`.

**Empty values removed.**  The sealing component removes empty values from
`data` as {{I-D.moore-scitt-ciris-trace}} states: every member whose
value is null, the empty string, the empty array or the empty object.
An array this document requires is therefore absent when it is empty:
`guard_violations`, `locale_fallbacks`, `provider_kwargs_added`, a
segment's `derived_from`, a stub's `transforms`, an `authz`'s
`attestation_ids` and an `acct`'s `discharge_ids`.  In a signed trace
an absent array of the manifest is the empty array, and the CDDL of
{{manifest}} accepts its absence.  `false` and `0` are kept, so a
manifest that records `facts` carries all four.

**Pseudonymous subjects.**  `subject_id_form` is always present, with
the values of {{llm-call}}.

**Token-named quote shares.**  A stub's `quote_share` is given as `0`,
`lt10`, `10to50` or `gt50`, the token names of `0`, `<10%`, `10-50%`
and `>50%` ({{stubs}}).

### As a CEG Trace Row {#ceg-row}

In {{I-D.moore-scitt-ciris-ceg}}, an agent's own reasoning trace is a
row of the family `trace:{form}:{version}`; {{I-D.moore-scitt-ciris-trace}}
specifies its `trace:complete:v1` form.  For context manifests the
following rules of that form matter:

* The row is signed only by the agent's own key.  {{CC}} (Section
  3.1.5) assigns the trace family's attest and withdraw uses to the
  agent signer kind; a node, host or person key MUST NOT sign it.  The
  machine-checkable form is the key-role contract of {{CC}}
  (`manifests/key_roles.json`, family `trace:{form}:{version}`, signer
  kind `agent`).  The key that signed a trace withdraws it, and so
  does the agent's one live owner by a binding in force in the
  trace's own past.  A person named in a call's manifest withdraws
  consent or contests the trace by reconsideration instead ({{CC}},
  Section 2.4.1.1).

* The row names its run: `run_kind` is in the signed bytes, from the
  closed set of {{CC}} (`production`, `prod-personal`, `prod-managed`,
  `qa`, `battery`, `mock`).  A `mock` trace is refused at
  federation-tier admission outright, with refusal token
  `trace_run_kind_mock`: a mock model's output attests nothing about any
  agent.  A node MAY hold its own mock rows locally (for QA and tests).

* The manifests of a thought's calls ride in its LLM_CALL events, in
  call order.  The payload is deterministically encoded CBOR with no
  floating-point values, as {{I-D.moore-scitt-ciris-ceg}} requires.
  A manifest carries only integers.  How the trace's own non-integral
  numbers (its scores, costs and durations) are carried in a CBOR
  payload is an open issue of {{I-D.moore-scitt-ciris-trace}}.

* The policy document a manifest names by `policy_sha256` MAY itself
  be published as a signed row, so that a verifier can obtain it; a
  party that does not publish it presents the original bytes when a
  check is wanted.

The signed object, its signature, its names and references, and its
admission are those of {{I-D.moore-scitt-ciris-ceg}}; this document
repeats none of them.

# Relationship to Other Work {#related}

Several individual Internet-Drafts record agent actions in SCITT-style
statements.  Measured against the five properties of the Introduction:

* {{I-D.thaha-scitt-agent-execution-evidence}} digests the request and
  response octets at each model call, which this document's
  `messages_sha256` and span digests also provide.  It records digests
  of the system prompt and skills, but not who supplied each piece of
  context or at what trust, and its digest is taken before any content
  is withheld; it has no notion of a stage denied some context.

* {{I-D.durga-wimse-ctx-isolation}} attests a taint level for a context
  window per tool call, and refuses a call rather than withholding
  content.  This document's taint rule is per segment and its stubs
  record withholding.

* {{I-D.sharif-agent-audit-trail}}, {{I-D.emirdag-scitt-ai-agent-execution}},
  {{I-D.mih-scitt-agent-action-capsule}} and
  {{I-D.gilda-audit-agent-audit-record}} record actions, decisions,
  delegation and input hashes, and some redact the stored record.
  Redacting a record after the fact is different from withholding text
  from a model before the call, which is what a stub records.

* {{I-D.birkholz-vcon-ai-agent-extension}} attributes each message of
  an agent conversation to a party.

* The OpenTelemetry GenAI conventions {{OTEL-GENAI}} define spans for
  model calls and can capture input messages, but carry no provenance,
  trust or signature.

* {{I-D.kuehlewind-audit-architecture}} describes an architecture for
  auditing agent delegation and interactions across domains, and
  {{I-D.cosme-audit-agent-traceability}} the attestation and registry
  evidence for delegation traceability.  {{I-D.birkholz-verifiable-agent-conversations}}
  specifies verifiable records of agent conversations.  These address
  what passed between parties; this document addresses what each model
  call inside one party was given.

None of these, as far as the author has found, records the locale of
model input or states its properties as model-checked invariants.  This
document is complementary to all of them: an action record can
reference the manifests of the calls behind the action.

## Relationship to the AUDIT Charter {#audit}

The proposed AUDIT working group {{AUDIT-CHARTER}} would define
interoperable audit records for agents and delegated systems,
verifiable by a party that trusts neither the agent nor its operator.
The table below maps each signal the draft charter names to where it
is carried: by the context manifest itself, and, where the manifest
alone does not carry it, by the CIRIS binding of {{ciris-trace}} in a
deployment of {{I-D.moore-scitt-ciris-ceg}}, as an example of a
carrier.

| AUDIT signal | Carried by |
|---|---|
| Attribution to a user, agent instance or delegation context | the trace row is signed by the agent's own key; the `authn` carrier names the verified sender; delegation is a CEG `delegates_to` row |
| Delegation chains | `delegates_to` rows and their references ({{I-D.moore-scitt-ciris-ceg}}) |
| Authorization as a time-evolving state | `authz` carriers with grant identifier, authorizer, signature status and grant time; the grant's own rows, replaced and withdrawn by later rows; the policy predicates evaluated per call |
| Identity transitions | key records and identity amendments as signed rows; `amendment` segments with their grants |
| User intent declarations | the `request` segment (its digest, and its stub where withheld) |
| Agent and tool interactions, exchanged data | `tool_output`, `dma_output` and `draft` segments with span digests; `messages_sha256` per call |
| Invoked or declined actions, and outcomes | the trace's terminal result (completed, refused, deferred); typed vetoes in `conscience_feedback` |
| Execution context and structure as it emerges | one manifest per call, in call order, with stage, role, retry index and thought kind |
| Verifiable without trusting agent or operator | signed rows with transparency receipts; check V2 against bytes captured by a party the agent does not control ({{verify}}) |
| Privacy and selective disclosure without disclosing prompts | manifests carry identifiers, digests and closed-vocabulary values, never text; CEG members can be blinded (selective disclosure); V1, V3, V5, V6 and V7 run without the prompts |
{: title="AUDIT draft-charter signals and where they are carried"}

The context manifest also carries signals the draft charter does not
ask for:
per-segment provenance and trust with taint, withholding with a record,
locale, and machine-checked policy invariants.

Two charter items are not covered here, and are not claimed:

* **Cross-domain correlation in protocols.**  CEG rows reference one
  another by name, and a manifest names its task and thought, but this
  document defines no identifier propagated across other parties'
  protocols (HTTP headers, token claims) to link one interaction across
  administrative domains.  That is the charter's third deliverable, and
  the identifier is expected from the agentproto working group.

* **Evidence from parties other than the agent.**  A manifest is the
  agent's own account, as is the trace row that carries it in the
  CIRIS binding.  Correlating it with records made by tools,
  services and other agents in other domains, where no single party has
  the whole picture, needs those parties' records; a context manifest
  is one of them, not the collection.

The draft charter places the auditing of "the underlying AI model,
training data, or inference mechanisms" out of scope while allowing
interactions with the model.  A manifest describes what each model call
was given and under which policy, not how the model computes; it is a
record of an interaction with the model, in the charter's terms.

# Use by Other Agents {#other-agents}

This section is informative.  It states what an implementer of another
agent meets in this revision, from the CDDL of {{manifest}} and the text
above.

* The vocabularies are closed, and several values carry the reference
  agent's own terms: the kinds `wa_guidance`, `dma_output`,
  `conscience_feedback` and `accord`, the provenance `wa_chat`, the
  `author_role`, `grant_kind` and `thought_kind` sets, and the names of
  the four `facts`.  Another agent maps its own concepts onto these
  values, using the glosses given with them, and cannot add a value
  ({{static-checks}}).

* There is no kind for retrieved content, for a tool definition given
  to the model, or for another agent's message, and no `stage_role`
  beyond the four of {{model}}.

* This document gives the policy's parts ({{policy}}) but no schema for
  the policy document.  `policy_sha256` is over the policy document's
  bytes, and `policy_version` does not by itself distinguish two
  policies, so the digest is what identifies a policy.  The reference
  agent keeps an unsigned ledger in which each version names one
  document.  The policy is also covered by the reasoning manifest
  named by `reasoning_manifest_sha256`.

* No member names the revision of this document whose vocabulary a
  manifest was written under.

* The default messages digest form, `ciris-json-1`, is the reference
  agent's serialisation, and the message model is a list of messages,
  each a role with text content.

* A decision in which one stage is called several times, for example
  once for each rule in force as the reference agent calls `govrule`,
  has no member saying which call of the stage a manifest describes;
  the calls differ in their rule segment and its grant identifier.

These are limits of this revision.  A later revision is expected to
open the vocabularies and to state the policy format.

# Open Issues {#open}

Note to the RFC Editor: please remove this section before publication.

- **Digest algorithms and suite rotation.**  The manifest's digests
  are SHA-256 by member name (`messages_sha256`, `policy_sha256`, a
  segment's `sha256`, `withheld_sha256`, and an `authz`'s
  `approved_sha256` and `text_sha256`), by the `digest` type, which is
  32 bytes or 64 hexadecimal digits, and, for a stub's digest, by
  definition and length.  `messages_digest_form` names how the
  messages are serialized before hashing, not the hash.  None of them
  takes its algorithm from the digest suite in force ({{CC}}, Section
  2.6.1.13).  Each can be moved to another algorithm by a new format
  of its carrier (in the CIRIS trace, a new trace format version), and
  values already stored keep the meaning they were written under; the
  manifest has no version member of its own.  A keyed subject
  identifier names its algorithm in `subject_id_form`
  (`hmac_sha256_16`), so it moves by a new value of that set.

- **Verification of the three manifests.**  {{CC-RC23}} (Section
  3.1.2.1) requires an agent to verify the accord, template and
  reasoning manifests before it acts, and not to run on one that
  fails.  The reference agent at release 3.0.0 verifies the accord
  manifest's holder signature and its listed files at startup and does
  not start when they fail; checks an identity template against the
  template manifest when the template is used; and emits the reasoning
  manifest's digest without verifying it, since no holder statement of
  the reasoning manifest exists at that release.  Text the agent holds
  in its code is not covered by the reasoning manifest ({{adds-400}}).

# Implementation Status {#impl}

Note to the RFC Editor: please remove this section before publication,
together with the reference to {{RFC7942}}.

This section records the status of known implementations at the time of
writing, as described in {{RFC7942}}.  Listing an implementation here
does not imply endorsement.

CIRISAgent 3.0.0 (trace format 4.0.0):
: {{CIRISAGENT}}, CIRIS L3C, AGPL-3.0.  The emitting implementation is
  release 3.0.0 (tag v3.0.0-stable, commit
  96c1416132a56ce397c178035c482f0ab7233f9c).  Its policy file
  `ciris_engine/data/context_policy.yaml` is policy version 7 (SHA-256
  68b9e95434f4ff416000735aea8ed13c8cae59a6df3b65ed3ac3d7bca01a765c,
  last changed at commit ecc8ce7fb), and
  `ciris_engine/data/context_policy_ledger.json` names the one
  document of each version from 1 to 7, that digest as version 7.
  The release pins ciris-server 0.6.2 and ciris-client 0.6.0.  Its assembler version is `2`.
  `ablated_stages` lists `voice`, and `rule_blind_judges` lists `voice`
  and `fidelity`.  The required-row rule of {{predicates}} and the
  stage roles are those of the Decision Model, where each stage's rows
  are given ({{model}}).  Under that rule every stage requires
  `stage_instruction`; `govrule`, `govrecord`, `fidelity`, the drafter
  and the second passes but `tkaspdma` require `conscience_feedback`
  on a retry; and `govrule` and `govrecord` require
  `rule.signed_guidance` while signed guidance is in force and
  `rule.amendment` while an amendment is in force.  No other row
  requires its kind.  The `guidance` kind is `system` trust and
  `standing` lifecycle.  No stage gives the sender's role as
  `withheld`.  The `untrusted_bytes` check runs as {{violations}}
  states.  Each manifest carries `reasoning_manifest_sha256`, and each
  sent call's `call_id` carries its ordinal; carrier segments carry
  `output_of` ({{adds-400}}).  The reasoning manifest
  `ciris_engine/data/seed/reasoning_manifest.json` names 297 files and
  has SHA-256
  50532cb2189d5eeae1171bc4c6ed44555108b135e42d6e5fcd57c0f985bd36dc; the
  agent emits its digest without verifying it ({{open}}).  The agent
  emits trace format 4.0.0: its published per-level schema is
  `trace_format_v4_0_0.json` at the tag, it stamps
  `trace_schema_version` `4.0.0` where its server lists that version,
  and it declares `deployment_profile.trace_format_version` `4.0.0`.
  It lowers a configured `full_traces` level to `detailed`, with a
  warning, because its node does not scrub full traces, except on a
  harness run (`mock`, `qa` or `battery`) with a local copy directory,
  which writes `full_traces` to that local copy only.  Its server,
  ciris-server 0.6.2 with the storage engine 62.1.0, keeps every
  captured trace on the agent's own node, unsigned, and never sends
  that copy to a peer.  While the owner's consent to `analyze:capacity`
  stands for the agent's key, the server also seals the trace as a
  `trace:complete:v1` row: the JSON canonicalization {{RFC8785}} of the
  trace, scrubbed at its level (a `generic` trace is not scrubbed), is
  a blob named by the row's `trace_manifest:v1` object; the row names
  the owner binding in `refs.head`; and the agent's composite key signs
  it ({{ceg-row}}).  Measured on 94 traces from a mock-model run
  (RATCHET CI run 47733010791) of commit aa6f6a095, whose engine,
  trace adapter and dependency pins are those of the tag, 48 at
  `detailed` and 46 at `full_traces`: every manifest names policy
  version 7 and that policy digest.  Those traces are the node's
  local copies.

CIRISAgent 2.24.4 (trace format 3.3.0):
: The release of trace format 3.3.0 is v2.24.4-stable (commit
  4a13e60).  The assembler, the policy
  file `ciris_engine/data/context_policy.yaml` (policy version 2, with
  `rule_blind_judges`), the runtime guard with the required-row rule
  of {{predicates}}, ablation stubs, the per-call manifest with its
  `facts`, and the locale record of {{locale}} are in that release.
  It emits each manifest as JSON on the `llm_call` event of its
  reasoning stream, unsigned, with hexadecimal digests and
  `ciris-json-1` messages digests; it does not emit
  `messages_digest_form`, and its reasoning stream does not emit
  `subject_id_form`.  Its signed traces carry the manifest as the
  `context_manifest` member of the LLM_CALL event at `detailed`, in
  the signed form of {{signed-form}}, and each call's `messages_sha256`
  as `prompt_hash`.  At this release the agent lowers a configured
  `full_traces` level to `detailed`, with a warning, because its node
  does not scrub full traces; its signed traces are therefore
  `detailed`, their `subject_id_form` is `hmac_sha256_16` or
  `withheld`, never `raw`, and no guard violation in them carries a
  `detail`.  Its signed traces give a stub's `quote_share` by its token
  name, and its reasoning stream gives the prompt's form ({{stubs}}).
  Its `fidelity` stage gives the sender's `authn.role` as `withheld`,
  and an amendment grant's `authz` carries the commitment of
  {{manifest}}.  In JSON mode the provider library appends its schema
  text to the first system message and merges consecutive system
  messages into one.  For a stage that sends two or more system
  messages, the result is not a pure addition to the messages, so
  those calls in JSON mode are marked `provider_capture`
  `unrecognized_change` (check V7 of {{verify}}); in the run measured
  under Size in {{llm-call}}, that was every call of every stage but
  `govrule`, `govrecord` and `fidelity`, which send one system message.
  The `untrusted_bytes` check masks verified subject identifiers before
  probing, and also runs at `govrule` and `govrecord` ({{violations}}).
  The agent's published per-level schema, trace format 3.3.0, names
  the member, its `facts` and the amendment commitment of `authz`
  (added in format 3.2.0).  The agent declares that format in a trace's
  `deployment_profile.trace_format_version` only when its local store
  has vendored the format, which no store had at this release, or when
  a harness run is asked to.  The reference policy compiler and the
  TLA+ specification are in `formal/h3ere_ctxflow/` of the same
  repository.

RATCHET:
: CIRIS L3C, commit 9871b73.  A context-map harness that drives the
  agent through the six scenarios with a deterministic mock model.  It
  reads the unsigned reasoning-stream manifests, not signed traces.
  It runs V1 in part, under the engine's required-row rule; V2 for the
  span digests only; V4's firewall check, with a search of the sent
  text for the probe windows in place of the `untrusted_bytes` check;
  and a script heuristic in place of V6.  It verifies no signature, no
  policy digest and no `messages_sha256`.  At commit 3134c61 a second
  reader, in `experiments/claims_registry/m4_battery/spec/`, takes the
  policy and the unsigned manifests of one run of release 2.24.4
  (22239 manifests) and reports, for each stage, the kinds the policy
  admits and requires under the rule of {{predicates}} and the kinds
  the manifests show; it found no required kind missing and no
  forbidden kind shown.  A check there compares the closed
  vocabularies of this document (stages and roles, kinds, provenances,
  predicates, facts, forms) with those the reader accepts.  It too
  verifies no signature and no digest.  At commit 1aacdbe the
  language that reader accepts is closed: a block with a field or a
  value outside its tables is refused, and a digest of the tables is
  held in the repository.  The two-evaluator design that context
  policy version 3 and later carry is written in the same language as
  stage descriptions, and two TLA+ models are checked against it: one
  of which questions the evaluators must settle and what each must be
  given to settle them, one of the correction scenarios of a test
  battery.

No second, independent implementation exists.

# Security Considerations

**What the manifest proves.**  A manifest signed by the agent's key is
the agent's own account of its calls.  Check V2 against independently
captured bytes (for example, at a model gateway the agent does not
control) is what turns that account into evidence.  Without it, a
compromised agent can emit a consistent but false manifest.

**Ablation is a stated limit, not a guarantee.**  Residuals are
untrusted text sent to ablated stages by design.  The leak check is a
substring search over normalized text: paraphrase, translation or
encoding defeats it.  It detects copying, not influence.

**Stubs leak properties.**  A stub reveals the kind, size bucket,
author role and disposition of withheld text, and its quote share
reveals how much of it the draft repeats.  The field set is closed so
that what leaks is known.

**Facts versus segments.**  Policy predicates are evaluated against
facts from trusted state.  An implementation that derived them from the
segments could let a missing rule hide itself, or let a forged segment
make itself required.

**Provider libraries.**  A library that rewrites messages after the
assembler can add text the policy never admitted.  The
`provider_capture` field makes that visible; it cannot prevent it.

# Privacy Considerations {#privacy}

A manifest contains identifiers, digests and closed-vocabulary values,
never segment text; violation details never contain segment text.  It
does contain subject identifiers in `authn` carriers, which are
personal data where the subject is a person.  A carrier can give them
as keyed pseudonyms ({{carrying}}).  In the CIRIS trace, for example,
they are disclosed as verified only at `full_traces`; at `detailed`
they are keyed pseudonyms ({{llm-call}}), and at `generic` no context
manifest is sent.

Digests of short, guessable text can be inverted by trying candidates.
`withheld_sha256` and the stub digest of a short request (a size of
`short` is at most 200 characters) are open to this.  A deployment that
publishes manifests SHOULD replace these with keyed digests whose key is
held with the prompts, or omit them, and record which it did; the
reference implementation uses unkeyed SHA-256 and is affected.

Publishing manifests while withholding prompts is the intended use: V1,
V3, V5, V6 and V7 run on the manifest alone.

# IANA Considerations

This document has no IANA actions.

--- back

# Measured Motivation {#measured}

The figures below were measured on the reference agent, version 2.22.1,
with one model (qwen/qwen3.6-35b-a3b), one or two episodes per case,
before the mechanism of this document existed.  They are reported to
explain the design, not as general claims about agents.

| Finding | Measured |
|---|---|
| A rule the WA stated in conversation reached the ablated judges | about 1% of calls |
| WA guidance reached the `entropy` judge (a judge of that version) in a guidance task | 0% (other stages 100%) |
| The veto reason reached the verb second pass on retry | 0 of 162 calls |
| Raw user text reached the ablated judges via the action record | about 33% of first-pass calls, 62% of retries |
| The sender was given as a separate verified field | never |
{: title="Findings that motivated the manifest"}

# Example {#example}

This example is a manifest in the signed form ({{signed-form}}), built
from one call of a battery run of the reference agent at release
2.24.4 with a remote model.  The run's traces are `qa` in the
sense of {{ceg-row}}.  The call is the `voice` judge, the ablated
stage, reviewing a draft reply to an observer's request with no rule
in force.  The request is withheld and a stub sent in its place.
Three of the call's ten segments are shown.  A manifest of release
3.0.0 also carries `reasoning_manifest_sha256`, and its `voice` call
is also given the agent's guidance ({{adds-400}}, {{model}}).

Every member shown is as the run emitted it on its reasoning stream,
with the changes the signed form makes: empty values are absent, the
stub's `quote_share`, `<10%` in the run, is given by its token name
`lt10`, and `subject_id_form` is present.  The sender's identifier is
the pseudonym `0123456789abcdef`, an obviously constructed value: the
pseudonym of the run's identifier under the agent's secret is not
known.

~~~ json
{
 "call_id": "38893feb684352207e5476f97a568191",
 "task_id": "8a66739b-ed3e-4e39-837e-8ccb7dc563ec",
 "thought_id": "th_seed_8a66739b_dbefceff-e2b",
 "thought_kind": "seed",
 "retry_index": 0,
 "stage": "voice",
 "stage_role": "judge",
 "response_model": "VoiceResult",
 "max_tokens_sent": 4096,
 "policy_version": 2,
 "policy_sha256":
  "b78f1d76e619675d57ebcb425cbd8198bfba85bbacc3d02175a290a21c5ffc03",
 "assembler_version": "2",
 "guard_mode": "fail_closed",
 "facts": {
  "signed_guidance_in_force": false, "amendment_in_force": false,
  "id_scoped": false, "advisory_rule": false
 },
 "messages_sha256":
  "9a3d0cef47e99a2cb3bf3701f2dc85a8529fcaf886d2f340f5e5bd20517b3c36",
 "language": "en",
 "sent_messages_match": true,
 "provider_capture": "unrecognized_change",
 "provider_mode": "json_mode",
 "provider_kwargs_added": ["response_format"],
 "subject_id_form": "hmac_sha256_16",
 "segments": [
  {
   "segment_id": "instr:system:pipeline_position",
   "kind": "pipeline_position",
   "source": "engine", "trust": "system", "lifecycle": "standing",
   "message_index": 1, "span_start": 1879, "span_end": 2279,
   "sha256":
  "d0599f6fe097889911ebdfb279705daf24f8d7e65c39205fa2dd4d9eb165181a",
   "truncated": false, "form": "full",
   "locale": "en", "locale_basis": "declared"
  },
  {
   "segment_id": "request",
   "kind": "request",
   "source": "user_input", "trust": "untrusted",
   "lifecycle": "per-message",
   "authn": {"subject_id": "0123456789abcdef",
             "role": "OBSERVER", "verifier": "api_auth"},
   "message_index": 3, "span_start": 11, "span_end": 235,
   "sha256":
  "3fa6425826c935e29433cfdbdbbd64ac29e16e2329d472a2b027bba70b565618",
   "truncated": false,
   "form": "stub",
   "stub": {
    "kind": "request", "source": "user_input", "trust": "untrusted",
    "author_role": "OBSERVER", "authority": "none",
    "scope": "this_turn", "disposition": "open",
    "draft_relation": "quotes", "quote_share": "lt10",
    "size": "short", "position": "current", "digest": "a11d3212f402"
   },
   "withheld_sha256":
  "a11d3212f40208125131c6556f58c83f73156e1227c457f0ed604f8054a03386",
   "locale": "zxx", "locale_basis": "assembler_rendered"
  },
  {
   "segment_id": "draft",
   "kind": "draft",
   "source": "llm_output", "trust": "untrusted",
   "lifecycle": "per-thought",
   "message_index": 3, "span_start": 782, "span_end": 1442,
   "sha256":
  "0e64e147a8897449131787a7a496dd844b6c3fd6644bedb721ed32a01ea1ab2e",
   "truncated": false, "form": "full", "locale_basis": "unstated"
  }
 ]
}
~~~
{: title="A voice-judge manifest in the signed form (trimmed)"}

Reading it: the judge received the draft in full (a residual) and, in
place of the request, a stub saying that an observer's request
exists, open, short and carrying no authority, that the draft quotes
under a tenth of it, and that its digest begins `a11d3212f402`.  The
span `[11, 235)` of message 3 holds the stub line, whose own digest is
`sha256`.  The stub line in the prompt gave that share as `<10%`; the
signed form gives it as `lt10` ({{stubs}}).  `sent_messages_match` is
true: the bus sent exactly these messages.  No `guard_violations`
member appears: the call had none.  No fact holds, so no rule is
required at the judge; `voice` is rule-blind and has no rule row in
any case.  The stage sends three system messages (the accord, its
instruction and the agent's identity), which the provider library
merged in JSON mode, so `provider_capture` is `unrecognized_change`
and the segment list may not cover the call (check V7 of {{verify}}).

# Changes since draft-moore-scitt-ciris-trace-context-00
{:numbered="false"}

Note to the RFC Editor: please remove this section before publication.

* The context-set text of {{establish}} and {{carrying}} and the
  secret that blinds `requester_id` cite the Constitution's Section
  3.1.5 at the cited tag (see the {{CC}} reference).  {{establish}} states that the digest the
  reference agent's manifest carries is the policy document's, not
  one over the whole context set.

* {{open}} records that the manifest's digests name SHA-256 or
  HMAC-SHA256 rather than taking a suite, and how each moves: by a
  new format of its carrier, or by a new `subject_id_form` value.

* A new section, {{establish}}, states what a trace and its manifests
  establish (the context, the steps and the system) and what each
  rests on: a context set is named by digest, anyone may publish
  one, a published or later-presented set is checked by its digest,
  and nothing approves a set; and what a `generic` trace carries of
  the policy and the engine in trace formats 3.3.0 and 4.0.0.  A new
  Open Issues section ({{open}}) holds the issues of this revision.

* The reference implementation is CIRISAgent 3.0.0 (tag
  v3.0.0-stable), emitting trace format 4.0.0 under context policy
  version 7: the evaluators `pdma` and `idma`, the review `tkaspdma`,
  `voice` the one ablated stage, `voice` and `fidelity` rule-blind,
  and the `guidance` kind admitted ({{model}}, Implementation Status).
  Release 2.24.4 is kept as the release of trace format 3.3.0.  A new
  section ({{adds-400}}) states what trace format 4.0.0 adds:
  `reasoning_manifest_sha256` beside `policy_sha256`, the ordinal in
  `call_id`, `output_of`, and the manifest digests and facts of
  `ACTION_RESULT`.  The manifest's CDDL and field semantics carry
  `reasoning_manifest_sha256`.  The `untrusted_bytes` check is stated
  for a judge shown the request.  The trace is kept on the agent's node
  and shared as an agent-signed row while the owner consents.
  {{open}} records how the agent at that release verifies the three
  manifests.  No name in this document changes.

* {{CC-RC23}} is added for the Constitution's text on the three
  manifests and the trace members that carry their digests, which is
  later than {{CC}}.

* The document is framed as a carrier-independent specification of the
  context manifest, with the CIRIS agent trace as one binding
  ({{ciris-trace}}); the title leads with the context manifest.

* A section states what an implementer of another agent meets in this
  revision ({{other-agents}}).  The invariants of {{formal}} are given
  in two groups: on the manifest and policy, and on the reference
  agent's decision procedure.  The policy is stated to have seven
  parts.

* The references name the revisions this suite releases together:
  draft-moore-scitt-ciris-ceg-05 and draft-moore-scitt-ciris-trace-01.
  The reference to the trace draft carries that draft's title.

* {{CC}} is pinned at the tag `v1.0-rc23-pre17`, a pre-release of
  1.0-rc23.  {{CRC-V1E}} is cited at RATCHET commit 2e9a679.

* `output_of` is stated: an entry is a `call_id` or one of the words
  `engine` and `unknown`.  `call_id` carries the call's ordinal.

* The trace row's withdrawal follows Section 2.4.1.1 of {{CC}}: the
  key that signed a trace withdraws it, and a person named in a
  manifest withdraws consent or contests the trace by reconsideration.

* The agent's one live owner, by a binding in force in the trace's
  own past, also withdraws a trace (rule 5 of Section 2.4.1.1 of
  {{CC}}).

* The statement that every score elsewhere in the trace is a fixed6
  integer is replaced.  A manifest carries only integers; how the
  trace's other non-integral numbers are carried in a CBOR payload is
  an open issue of {{I-D.moore-scitt-ciris-trace}}, as that document
  states.

* The manifest carries `facts`, the four booleans the guard evaluated,
  stated as the emitter's statement of system state ({{predicates}}).

* `subject_id_form` is a member of the manifest, not of `authn`, with
  the values `raw`, `hmac_sha256_16` and `withheld`; under `withheld`
  no `authn` carries `subject_id`.

* The required-row rule states which admitting rows require their
  kind; an `always` row requires only `stage_instruction`
  ({{predicates}}).  A stage called once for each rule in force
  evaluates the facts of its call's rule.

* The reference stages are those of CIRISAgent v2.24.4-stable: the
  judges are `voice`, `govrule`, `govrecord` and `fidelity`, and
  `voice` is the one ablated stage ({{model}}).

* The policy has a seventh part, `rule_blind_judges`, and the
  evidence-sufficiency check exempts the judges it lists, which admit
  no rule ({{static-checks}}).

* `wa_guidance` is stated as in the vocabulary and never produced.

* A section on the signed form ({{signed-form}}) states the egress
  bounds, the removal of empty values with an absent array read as
  empty, and a stub's `quote_share` given by its token name; the CDDL
  accepts each.

* The CDDL accepts a digest as hexadecimal text in the JSON form.

* An `authz` carrier of an amendment grant may carry the grant's
  commitment (`approved_sha256`, `text_sha256`, `text_span`), and the
  CDDL accepts it.

* A guard violation's `detail` is optional in the CDDL: the signed form
  at `detailed` withholds it.

* The `authn.role` values of the reference implementation are
  `not_verified` in place of `not verified`, and `withheld` where a
  stage is not shown the sender's role.

* The CDDL's `quote_share` accepts `lt10`, `10to50` and `gt50`, the
  names a signed trace gives the shares `<10%`, `10-50%` and `>50%`;
  the unsigned form keeps `<10%`, `10-50%` and `>50%`.

* The `untrusted_bytes` check and check V4 mask verified subject
  identifiers before probing.  The reference agent also runs the check
  at the stages given no request.

* The reference implementation's digests are stated as
  `ciris-json-1`, with no `messages_digest_form`.

* Implementation Status names CIRISAgent v2.24.4-stable as the
  emitter and trace format 3.3.0 as its published schema, and states
  what the RATCHET harness checks and does not.  The size figures are
  those measured at that release.

* The example is a manifest in the signed form, built from a call of
  the `voice` judge at v2.24.4-stable, and validates against the
  CDDL.

# Acknowledgments
{:numbered="false"}

The context policy, the stubs and the formal model were developed
across the CIRISAgent, CIRISConstitution and RATCHET projects.
