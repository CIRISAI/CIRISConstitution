# CSD: the CIRIS Specification Document

**Standard**: CSD, proposed spec string `ciris/csd/1`
**Status**: draft, proposed for CIRISConstitution. Not frozen, not signed.
**Owner**: CIRISConstitution (CC), at `csd/CSD.md`.
**Depends on**: BCP 14; CC `manifests/ui_primitives.json`, `manifests/transitions.json`,
`manifests/namespace_registry.json`, `manifests/family_model.json`, `manifests/topology_vocabulary.json`; HSL
(`draft-moore-ciris-hsl-00`, spec `ciris/hsl/0`) for Section 9 only.

## Abstract

The CSD is CIRIS's contract with the person it serves. CIRIS exists to serve people, and a person meets it through a
screen. A card states that contract for one screen: what the screen tells the person, and on what backing; what it asks
before it acts for them (L6); and that it sends only what it showed (L7, L12).

The rest of this text is the format and the checks that make the contract refusable before the screen is built. A card
describes one screen of a CIRIS client as data that a tool can check. It names the mission the screen serves, the fields
it shows, the states it draws, the routes it reads and writes, the inputs it is a function of, what the person can do,
and a flow that a machine runs. This text defines the card, the registry it cites, the thirteen laws every screen keeps,
a fourteenth that is a ratchet and a fifteenth that a runner holds, the checks, and a designed profile that binds a
claim to the server edition it was made under.

## 1. Introduction and scope

### 1.1 What a card is

A card is one Markdown file. Its normative content sits in typed fenced blocks, and its prose is never parsed. A card is
written before the screen exists, grows as the screen is built, and stays true as the screen changes. A specification
whose claims cannot be checked is a document, not a contract, so every rule below names what a checker does with it.

### 1.2 What the standard provides

The standard has three layers. A card MAY adopt the first alone.

1. **What the screen shows.** Stage, surface, fields, the four states, contracts and a flow (Sections 3 and 7.9).
2. **What the node holds when a test looks.** The topology a flow needs (Section 8).
3. **The screen as a function of its inputs.** Inputs, drawn instances, acts, and thirteen laws checked in every state
   they allow (Sections 4 to 7).

A designed profile (Section 9) adds evidence under a server edition. It is not yet checked by any implementation.

### 1.3 Conformance classes

A **Core card** carries the blocks of layer 1 and a single `stage:`. A **Behavioural card** is a Core card that also
carries `csd:inputs`, `csd:view` and `csd:acts`. An **Evidence card** is a card that also adopts Section 9: it carries
`csd:evidence` and an `editions:` map.

A checker MUST treat a card with no `csd:inputs` block as a Core card, and MUST NOT infer a law failure for it. Every
duty that names a cut, an edition or Section 9 applies to an Evidence card only. A Core card's `stage:` line is complete
as it stands.

### 1.4 Where the standard stands

A screen is the last link of a chain that starts at the Constitution's promises. CC's manifests state the rules and the
model. A card cites them, a client's code implements the card, and a flow shows on a real node that the two agree. This
standard owns the card format, the laws of a screen and the checks. It does not own the rules, the model or the
manifests. Where a card and the model disagree, the card MUST follow the model.

### 1.5 Companion files

CC is asked to publish, beside its other manifests, files named `manifests/csd_*`: the block grammar, the stage table,
the reason tokens, the shape of `csd:evidence` and `csd:stake`, and known answers for planted defects. They do not
exist. Until they do, the tables in this document are the definition. This standard does not specify how a client is
built, how a node computes a row, or how a model is explored. It names no language, toolkit or repository layout.

## 2. Requirements language and terms

### 2.1 Requirements language

The words MUST, MUST NOT, REQUIRED, SHOULD, SHOULD NOT and MAY are used as in BCP 14 (RFC 2119 and RFC 8174) when, and
only when, they appear in capitals. Each normative sentence in this document is at most forty words. Examples in code
blocks use invented names and are illustrative only.

### 2.2 Terms

- **Card.** One CSD file, with its blocks.
- **Surface.** A place in the client that a person can navigate to. The **screen** is what is drawn for it.
- **Tag.** The stable identifier of one drawn element, used by flows and checks.
- **Instance.** One declared use of a primitive on a screen.
- **Primitive.** A reusable part of a screen, from the registry.
- **Registry.** CC's `manifests/ui_primitives.json`.
- **Read.** A question the screen asks the node.
- **Preview.** The node's answer to "what would this write do".
- **Write.** An act that sends a row to the node.
- **Write in flight.** A write that runs past its press, such as an upload.
- **Row.** A signed object a node holds, as CC defines it. Its **family** is its namespace.
- **Flow.** A sequence of steps in the UI language of Section 7.9.
- **Cut.** The context a claim is made in, as HSL Section 4.2 defines it. In this standard a cut is a server edition
  (Section 9.2).
- **Stake.** A claim frozen before its run, as HSL Section 4.5 defines it.
- **Checker.** A tool that reads cards and answers as Section 10 requires.

## 3. The card

### 3.1 Form

A card MUST be one file. Its normative content MUST be in fenced blocks written ` ```yaml csd:<name> `. A checker reads
only those blocks for rules, and never the prose around them.

A check over self-describing text finds the paragraph that describes a defect and passes. Typed blocks keep "what
executes" apart from "what explains".

A card's body SHOULD have these headings, in this order:

1. **Mission.** One falsifiable paragraph: "a person can now ...", and the principle it serves.
2. **Surface.** Screens, tags, fields, states, and what the card writes.
3. **Contracts.** The routes each value comes from, and who owns each.
4. **Flow.** The flow, verbatim.
5. **Acceptance.** Functional, Tests, and Untested.

A block MAY sit under any heading. A card MUST NOT declare the same block twice, except `csd:shows` rows, which a card
MAY split across headings.

### 3.2 Header

A card MUST begin with these lines.

```
**CSD**: <card id>
**Flow**: <locator of the flow file>
**Client floor**: >=X.Y.Z
**Origin**: <reference to the request or tracker item>
```

`Client floor` is the client version the flow was written against. It is a floor, not a pin. `>=X.Y.Z` says it was
written against release X.Y.Z. `>X.Y.Z` says that no released client at or below X.Y.Z carries the surface. `unreleased`
says that no release carries it, because the flow describes an unmerged change.

A flow MUST refuse to run against a client below the floor, loudly, as "cannot start". A tag that does not exist yet
fails as "element not found", which cannot be told from a broken app. A card for an unmerged change SHOULD say
`unreleased`, because a numeric floor stops refusing the moment the next release is cut.

### 3.3 The stage

```yaml csd:stage
stage: building        # envisioned | sketched | building | testable | verified | shipped
owner: <who holds the pen at this stage>
day_one: false         # optional; true for a card a person meets on the first run
```

This is the Core form. An Evidence card also states `editions:`, a map from cut id to stage (Section 9.7).

| stage | pen | what a checker MUST require |
|---|---|---|
| `envisioned` | steward | Mission is falsifiable. Every `ceg:` family resolves. |
| `sketched` | client | Surface, fields, states and flow parse. Floor is `unreleased`. Tags MAY be `proposed:`. |
| `building` | substrate | Contracts present. No `unconfirmed` field unless it names `blocked_by`. Field types match the route. |
| `testable` | client | Floor is not `unreleased`. Every field is asserted in the flow or disclaimed. No `proposed:` tag. Topology covered (Section 8.3). |
| `verified` | steward | Acceptance is signed. The untested list is accepted. The flow is green on its declared platforms. The gallery holds a shot per step. |
| `shipped` | none | Floor names a published version. |

An Evidence card meets three further requirements, each under the stage's own cut. At `building` and above, every route
it cites has an answer under the cut (Section 9.4). At `testable` and above, no gap is blocked on an open question
(Section 9.8). At `verified`, a scored stake backs a run (Section 9.6).

**Absence is stage-relative.** A `sketched` card with unconfirmed contracts is correct. The same card at `building` is
waiting on someone who has stopped. A checker MUST tell them apart, and MUST name the missing row when it refuses.

**Three states, not two.** A field that no route serves stays `unconfirmed`. Once someone has asked and the owner has
declined, the field names the reference that says so.

```yaml
  - ceg: "example:{kind}"
    type: unconfirmed
    blocked_by: <tracker reference>      # or a list
```

A checker MUST accept this at `building` and MUST refuse it at `testable`. A malformed reference MUST fail. A
`blocked_by` on a field that has since been confirmed MUST fail, because a blocker that outlives its gap is drift.

**A stage never advances itself.** The pen-holder edits `stage` deliberately. A checker MUST refuse an advance whose
requirements are unmet. It MUST NOT infer readiness from a green run.

**Day one.** A card MAY state `day_one: true` or `day_one: false` in its `csd:stage` block. Any other value MUST fail. A
day-one card is one a person meets on the first run of a new install. Section 7.6 states what its open gaps owe. The
card explorer does not hold this rule. A separate check of gaps and cases does.

### 3.4 The surface

```yaml csd:surface
surface: <surface id, verbatim from the client's navigation>
screen: <the screen the router lands on>
scopes: []        # optional
```

A card names the surface, not the route to it. The hop from the start of the app to the surface is derived from the
client's navigation tree. A card MUST NOT write it down, because a second source for the hop drifts silently, and a
wrong hop looks like a screen that failed to render.

A checker MUST resolve `surface` through the navigation tree and MUST fail at load when no path reaches it. Known keys
are `surface`, `screen`, `scopes`, `flow_only`, `entry` and `exit`. Any other key MUST fail. An unread key is not
harmless: the checker skips the checks it was meant to drive.

A screen that no navigation row reaches says `surface: null`, `flow_only: true` and an `entry:` that says how a person
arrives. The checker MUST fail it if navigation can reach the screen. A card that is reachable, but whose hop the
navigation tree cannot express, MUST NOT use `flow_only`. Screens whose code renders one shared component are
**siblings**. They share one card for any rule that asks whether two cards describe the same door, and a card still
names one screen.

### 3.5 Fields: `csd:shows`

```yaml csd:shows
registry_sha256: <pin of the namespace registry>
fields:
  - ceg: <family>
    member: <member>           # optional: one member of a row of that family
    use: display-only          # read | display-only | emit
    type: float
    example: 0.68
    renders: "what the person sees for that example"
    tag: <tag, or proposed:<tag>>
    assert:
      relation: {op: min_of, of: [<family>, <family>]}
```

One row describes one rendered value. The constitutional family is the field's identifier, so the vocabulary and the
screen contract are one table.

| key | meaning | checked against |
|---|---|---|
| `ceg` | the family, spelled as the namespace registry spells it | the pinned registry, or the reserved `x_private:` prefix |
| `member` | optional: the member of a row of that family that the value is | the members CC types for that row |
| `use` | `read`, `display-only` or `emit` | the registry's `reserved` and `reserved_rule` |
| `type` | `string`, `int`, `float`, `bool`, `enum[...]`, `list[...]`, `timestamp`, `unconfirmed` | the route, from `building` |
| `example` | a literal as it would arrive | its shape only |
| `renders` | what the person sees for the example | prose |
| `tag` | the tag that carries it | a flow step by `testable` |
| `assert` | the predicate the flow enforces | the language of Section 7.9 |

An `emit` on a reserved family that this component does not own MUST fail at load. An `example` SHOULD be a redacted
real value, and an invented one where none exists. It MUST NOT be a live credential or key.

**A member of a row.** A row MAY carry `member:` beside `ceg:`. The value drawn is then that member of a row of that
family, and the row's `ceg` MUST be a registered family. A checker MUST resolve the name against the members CC types
for the row: those every row's envelope carries (CC 2.6.1.4), and those the family's own rule carries. CC's
`manifests/signed_object_v2.cddl` types the envelope, and the `body` cell of CC's `manifests/family_model.json` lists a
family's members. A name that neither carries MUST fail.

**The private-use prefix on a card.** `x_private:<name>` marks a value that no row of a registered family carries, such
as a node's composed answer or a card's own local. It also marks a member whose shape CC does not publish, as CC 3.3.13
leaves the members of a Source struct to their owner. It is not the Private Use family of CC 3.1.7, and a checker
checks nothing after the prefix. A card SHOULD NOT use it for a member that CC types.

**Parameterised families.** A card that binds a placeholder segment states it, as `bind: {domain: medical}`, and a
checker MUST validate each segment against its class. Case is byte-exact, and a consumer MUST NOT fold it. A malformed
segment MUST be refused with the registry's own token.

### 3.6 States: `csd:states`

```yaml csd:states
populated: {tag: <tag>}
empty:     {tag: <tag>, renders: "the sentence for nothing here"}
loading:   {renders: "a progress affordance, not the empty sentence"}
error:     {tag: <tag>, renders: "the sentence for no answer"}
```

A card MUST declare all four. `error` MUST be distinguishable from `empty`. A screen that draws a failed read as an
empty one tells the person something more flattering than the truth. A safety surface that silently fails to render is
worse than one that is absent, because absence is at least visible.

How these four relate to the StateBlock states of the registry is an open question for CC. The registry has states, such
as `refused`, that are neither `populated` nor `empty`.

### 3.7 Contracts

Each value a card shows has a source: a route written in full, a local setting, or the word `unconfirmed` with the name
of whom it was asked of. A card MUST NOT guess a route. A route MUST be written `VERB /v1/a/{name}/b`, with no trailing
slash, no query and no ellipsis. A row with no verb matches any verb.

A checker SHOULD derive from the client's code every route a screen calls, and compare them with the routes the cards of
that screen cite. A route cited by a card that names any sibling screen (Section 3.4) counts as cited for every sibling.

- A route called and cited by no card is **uncited**. A new one SHOULD fail.
- A route cited and not called needs a row that says why, or it is **unused**.
- Two cards that newly call the same mutating route SHOULD fail. That is one card under two names, or one action with
  two doors.
- A baseline of recorded debt MAY be held, keyed by route. It MUST ratchet both ways, so that an entry no longer true
  fails until re-recorded.

Such a derivation reads source text and is heuristic. A checker MUST say so (Section 10.5).

**The other direction.** Every route in the server's published exact list SHOULD have a caller that a screen reaches, or
be accounted for in exactly one way. Either a card cites it and an open gap of that card names its path, or a row in a
list kept for the purpose names it with a class and a reason. The class is one of `operator`, `agent`, `probe`,
`device-to-device` or `not-client`, and each row is a human decision. A row for a route that the code reaches, or that
the server does not serve, is stale and MUST fail. A route that is accounted for both ways MUST fail. The card explorer
does not hold this rule. A separate route check does.

### 3.8 Acceptance

A card's Acceptance heading MUST hold three lists.

- **Functional.** What a person can do.
- **Tests.** What the flow asserts.
- **Untested and must be established.** What the flow does not prove.

A card with an empty last list is suspect, and a reviewer SHOULD refuse it. Every field in `csd:shows` MUST be asserted
in the flow or disclaimed under Untested, from the stage `testable`.

## 4. Inputs

What a screen draws is decided by exactly three kinds of input and nothing else (law L8).

| input | what it is | values |
|---|---|---|
| **context** | where the screen sits; fixed for a run | the registry's `context` keys |
| **local** | what the person has typed, picked or opened on this screen | `bool`, `text`, `enum` |
| **read outcome** | what the node said | `idle`, `pending`, `failed`, `ok` |

A `text` local is modelled as blank or filled. The registry's `read_outcomes` give the meaning of each outcome.

A context value is settled before the screen opens, and it is never a node's answer. A fact of the device that the
shell knows without asking, such as whether a camera can be used, is context. The kind of device the shell runs on is
such a fact, and the key `platform` names it. A change of a context value ends the run, and the screen opens again under
the new value. Anything a node says is a read.

### 4.1 Refusal is an answer

A refusal is an answer. A non-2xx status with a body is an answer. The outcome `failed` means that nothing readable
arrived. A card MUST NOT draw `failed` as a refusal or as nothing. Section 7.1 states what a refusal and a bare 404 owe.

### 4.2 What an `ok` read carries

An `ok` read carries declared values, each a bool or an enum. A card MAY restrict which combinations the node can send
with `where:` guards. Each guard MUST cite the server source it was read from.

### 4.3 Previews and writes

A **preview** is an answer to "what would this write do", taken over named local values. A **write** names the values it
sends, the preview that covers it, the row it puts on the node, the scope of the surface it is entered on, its stage,
and whether it is confirmed.

A **write in flight** runs past its press. It is `pending` from the press, and then `done` (the node answered; a refusal
is an answer) or `failed` (no answer). A write that declares nothing is instantaneous. The registry's `write_outcomes`
name the three outcomes.

### 4.4 A read asked again

A screen MAY ask a read again over the same inputs, by the effect `reask` (Section 7.4). The read keeps its outcome
until a new answer lands: `ok` with its answer drawn in its own state, or `failed`. From `idle` or `pending`, `reask`
is `ask`.

A re-read that gets no answer leaves a failed read failed, and leaves a held answer **stale**. The answer stays stale
until a re-read is answered, or until the answer is let go. An answered read is `ok` whether or not a re-read is
pending, and whether or not its answer is stale. L3 states what a stale answer owes. L11 is unchanged: a changed input
drops the answer, stale or not.

## 5. The registry and the tag grammar

### 5.1 The registry

CC's `manifests/ui_primitives.json` is the one list of what a card may refer to. A card MUST cite it and MUST NOT copy
its tables. It holds:

- the primitives, each with its prefixes, slots, bound input and laws;
- the tag prefixes, each owned by exactly one primitive, and the shell prefixes;
- the StateBlock states, each tied to the read outcome it is allowed under;
- the context keys, local types, read outcomes and write outcomes;
- the write verbs of a row;
- the laws, in short form (Section 6);
- the model's effects, breaks and `not_modelled` list.

A checker MUST fail when the registry it holds is not byte for byte the pinned copy, and when the registry breaks its
own rules. The registry's own checker names those rules. Where a pin is recorded is an open question for CC.

The registry holds nothing about any client. Where a client stands against each entry (its source file, whether it draws
the entry, the older prefixes it still uses) is that client's own file. A client that keeps such a file MUST key it by
primitive id and pin it to the registry's sha256. Its checker MUST fail when an id is in one file and not the other.

A new primitive, prefix, slot, state or law, or a changed meaning, bumps the registry's `draft` number. A new note does
not. To take a new draft, a client re-pins the file, then fixes every card the checker names in the same change.

### 5.2 The tag grammar

```
tag        = prefix "_" surface "_" instance [ "__" slot ] [ "." key ]
shell_tag  = shell_prefix "_" name
```

| part | rule |
|---|---|
| `prefix` | one lower-case word, owned by exactly one primitive |
| `surface` | the card's `surface` id with `-` written `_`; for a card with no surface, the `flow` id its `csd:view` declares |
| `instance` | declared in the card's `csd:view` or `csd:acts` |
| `slot` | from the primitive's closed slot list |
| `key` | which one of several: a row id, an option, a step; everything after the first `.` |

A surface id MUST NOT be another surface id followed by `_`, so that the split is unique.

**A notice.** A shell tag with the prefix `notice` is a standing state that the shell draws on every screen, outside
every card. Its name is its kind: `halt`, `stop` for an owner's stop, `call` for a ringing call, or `update`. A notice
MUST be present only while the answer it is drawn from says that the state holds (L3). The absence of a notice says
nothing. A control in a notice is an Action, and L5, L6 and L12 bind it. A standing state is an answer and never
context, so a card that depends on one reads it. This draft does not state the order when several notices hold, whether
a person may put one away, or what an operating-system notification may carry.

**A tag is written by nobody.** This binds a Behavioural card. A Core card MAY name its tags freely. The tag is derived
from the primitive, surface, instance, slot and key. In the client's code, one module MUST build every tag. Three
consequences hold.

- An instance drawn once per element of a collection declares `per:` and takes that element's id as its key. Two rows
  MUST NOT share a tag.
- A StateBlock's root tag is always present and its value is the state's name. A flow asserts the value, and does not
  search for which of several tags exists.
- A ConfirmSheet's confirm and cancel are slots of the sheet. They are not free buttons.

### 5.3 Older tags

Where the code still carries an older tag, the card records it under `was:`. A checker MUST print each old and derived
tag, so that a rename can be planned. Several old tags MAY map to one derived tag only when the instance carries
`was_why:`, a sentence saying why they became one. A `Choice` or a `per:` instance is a family and needs none.

A `was:` MUST NOT claim a `btn_` tag as the root of an instance that is only shown. A `was:` MUST NOT place `__`
anywhere but between a root and one of its own slots.

### 5.4 The namespace registry

`csd:shows` rows cite CC's `manifests/namespace_registry.json`. The pin is `registry_sha256`, the grammar hash, which a
wording edit does not move. A card MUST fail at load when a `ceg` family does not resolve in the pinned registry.
Section 3.5 states how a `member:` resolves, and what the `x_private:` prefix means on a card.

## 6. The laws

Thirteen laws bind every Behavioural card in each of its states. A fourteenth, L14, is held as a ratchet, and a
fifteenth, L15, on the drawn screen. A checker MUST hold each of L1 to L13 in every reachable state of the card. CC's
registry lists L1 to L13 and L15 in short form under `laws`. This section is their normative text. A conflict between
the two is an error to report to the owner of this standard, and neither wins silently.

CC is asked to model-check the laws in a `formal/csd/`, generated from `manifests/transitions.json` and
`manifests/ui_primitives.json`. That directory is proposed and does not exist. Until it does, nothing but a conforming
checker holds the laws, and a card MUST NOT claim more.

**L1. One owner.** Every tag prefix MUST have exactly one owning primitive. Every derived tag MUST name exactly one
instance. Two primitives MUST NOT claim one prefix. Two rows MUST NOT share a tag.

**L2. Exactly one state.** A StateBlock that is present MUST be in exactly one of its declared states in every reachable
state of the card. No state, or two, is a violation.

**L3. An honest zero.** A StateBlock's state MUST belong to the outcome of the read it is bound to. `error` MUST NOT be
drawn unless the read failed. `loading` MUST NOT be drawn unless the read is pending. `empty` and `populated` MUST NOT
be drawn unless the node answered.

Anything else drawn from a read MUST NOT be present unless that read is answered. Anything drawn from a preview MUST NOT
be present unless the preview is held. Anything drawn from the progress of a write in flight MUST NOT be present unless
that write is `pending`.

A number drawn from a write in flight MUST be what the node answered, or this device's own count of what it sent. A
device count MUST be drawn as sent, and MUST NOT be drawn as received, stored or delivered. Anything about what the node
holds MUST NOT be drawn until the node answers.

A write with no answer MUST NOT be drawn as refused, and `on_fail` MUST NOT have the same effects as `on_refused`, or
as any entry of it. After a failed `ask`, the last answer MUST NOT stay on screen under an error line.

A read asked again keeps what it holds (Section 4.4). While an answer is held, its StateBlock MUST stay in that
answer's state, and MUST NOT draw `loading` or `error`. After a failed read, a `reask` MUST leave `error` drawn until an
answer lands. While the held answer is stale, the StateBlock MUST draw its `freshness`
slot, and it MUST NOT draw the slot otherwise. `freshness` MUST say when the held answer was read, and that the last
read failed.

A refusal MUST take the entry of `on_refused` for the reason id it carries, where the write lists that id (Section
7.1). Every other refusal MUST take the entry `other`.

**L4. An honest number.** A Metric MUST show a value only when its read was answered and the value was sent. A default
zero MUST NOT be drawn as the node's number. A Metric bound to a write in flight MUST declare `count: sent` and MUST be
shown only while the write is `pending`.

**L5. A reasoned refusal.** An Action that is present and disabled MUST name the reason it shows. An act that is not the
reader's to know MUST be absent. CC states the ground.

> A stranger to an object sees no item on it. (CC 4.5.13)

A card writes `reason: null` for a disabled Action that draws no reason today. A checker MUST record each by act name,
and the record MUST only shrink.

**L6. Confirmed exactly as CC states, and only then.** CC states when an item is confirmed. This standard quotes it and
does not restate it.

> An item is confirmed before it is signed when the rows it would sign widen or have no way back. Every other item takes
> one step, so withdrawing, leaving and taking back are one step each. (CC 4.5.13)

A write MUST declare `confirm:`. The value MUST equal the `confirm` cell of CC's `manifests/transitions.json` for the
row's family and verb. Where the cell has stages, the write MUST declare `stage:` and the value is read at it. A stage
that the table does not name MUST fail.

Where the cell's `when` is `if_widens`, the card MUST decide widening by the rest of the same paragraph.

> Widening is read from where a row is entered: a row placed at the scope of the surface it is entered on does not
> widen, and a person's own space is the surface at `self`. A row placed at any other scope but `self` widens, as
> sharing from one's own space into a room, forwarding to another room or posting wider than the room does. A row
> addressed to one recipient is placed at that recipient too (CC 2.1), so it widens unless it is entered on a surface of
> that recipient alone. A withdrawal is one step where the signer's node keeps the signer's own copy, since attesting
> again is its way back (CC 2.4.1.1). (CC 4.5.13)

A write therefore states two scopes. `row.scope` is where the row is placed. `entered_at` is the scope of the surface it
is entered on, as the paragraphs below place it. The meaning of each `when` value is the manifest's `_meta.widens_when`,
which this standard does not restate.

On a card that reads `circle`, a write that names one circle as its surface MUST be sent only while the card is opened
in that circle. A checker MUST walk the card's states and hold it.

A scope is one of the seven values of `cohort_scope` (CC 2.1), and its group where the scope has more than one. A row
placed in another group of the same scope therefore widens. A circle is a place of the shell, and a card opened in one
is at the scope of that name. The `federation` circle is where the three scopes of the Commons are read (CC 5.2). Each
of the three is a scope of its own, so a row placed at `species` or `biosphere` from a surface at `federation` widens.

A row addressed to one recipient states `self`, and the quoted rule places it at that recipient too. No `entered_at` of
this standard names a surface of one recipient alone, so such a row widens on every card.

A write is drawn on a row where every act that issues it declares one `per:`, and an ItemRow that declares the same
`per:` is present wherever such an act is. It is entered at the scope of that row's item where both of these hold.

- A ScopePill that declares the same `per:` is present wherever such an act is, and draws that scope.
- The write sends nothing chosen or entered off that row, and no DestinationPicker places it. A local belongs to the
  card and not to a row, so the write's `sends:` is empty.

Such a write MUST say `entered_at: item`, and no other write MAY say it. An entry of a DestinationPicker is not an
ItemRow. The scope of a row's item is the scope of the surface that the row opens. A row that opens no surface in one
scope has no such scope. A ScopePill MUST draw a scope that a read serves, and MUST NOT draw a grouping of the client's
own. It MUST name the scope by its own name, one of the seven, so a row at `species` MUST NOT be drawn under the pill
of `federation`. On an ItemRow it MUST draw the scope of that row's item, and no other scope that the item reports.

A share or a forward sends a thing that was chosen before its destination. It is entered where that thing was chosen. A
thing chosen on an ItemRow whose ScopePill draws its scope is chosen at that scope. Any other thing is chosen at the
surface of the card it is chosen on. A destination picked or opened afterwards MUST NOT change `entered_at`. A card that
takes the thing by hand-off (Section 7.1) MUST read it so. A taken local that only names the destination does not make a
write a share or a forward. Where a card cannot name the scope the thing was chosen at, the write MUST name no
`entered_at`. A DestinationPicker chooses `row.scope`. A pick MUST NOT decide `entered_at`, and MUST NOT stand for the
confirm of a write that the quoted rule confirms.

Any other write is entered at the surface of the card it is drawn on: the circle the card is opened in, and its group
where the circle has more than one. On a card that reads `circle`, or that names one circle as its surface, that group
stays the card's claim (Section 11). A surface opened in no one circle, as a list of items of several circles is, has no
scope of its own, and a write entered on it MUST say `entered_at: self`. Where the cell's `when` is `if_widens`, that
write is confirmed exactly when its row is placed at any scope but `self`. A card opened in no one circle MUST NOT read
`circle`, and a filter over its list MUST NOT stand for one.

A write that names no `entered_at` has two readings in use, and each confirms at least what the quoted rule confirms.
The registry's `model.writes` reads it by the cell's boolean. A checker reads it by the row's scope alone. Which reading
binds is an open question for CC, and a card SHOULD name `entered_at` so that it does not arise. A write that the quoted
rule confirms at one placement and not at another MUST fail, because a boolean `confirm:` cannot decide it. Where a
transition's `undo` cell is false with source `gap`, the `confirm` value is provisional.

A write that the quoted rule confirms MUST be sent only from the confirm of a ConfirmSheet, except as Section 7.1 states
for a ruled `step` or `held` confirm. A card MUST NOT put a ConfirmSheet in front of a write that the rule leaves to one
step, except a stop as the end of this law places it. A checker MUST refuse that as it refuses a missing confirm.

A write in flight is decided once, at the press that starts it. A second confirmation MUST NOT be asked while it runs.
The same write MAY be started again while an earlier start is pending, each start with its own press, its own confirm
and its own outcome.

A ruling MAY confirm a write by a step the person takes, or by an answer held from an earlier step (Section 7.1). A
`confirm: false` against a cell that says confirm MUST still fail.

A ConfirmSheet MUST draw the four facts of the item as CC states them. A card MUST NOT write them as copy of its own.

> The impact says what moves, where it goes (the family's audience and tier), whether it widens or narrows, and whether
> it can be undone (the family's erasure route and lifecycle). So the four facts a confirmation shows are a lookup and
> never copy. (CC 4.5.13)

An `undo` cell that is false with source `gap` means that nobody has written the way back down. A screen MUST NOT draw
"cannot be undone" from it, and MUST NOT draw "can be undone" from `if_widens`. The table says what the row offers, and
it is not a claim about the effect in the world.

CC adds a rule for a stop. It reads where the control is drawn, and the cell of the table does not change.

> A stop that can be undone is also confirmed where its control is drawn on a surface the person reaches without
> choosing to go to it, since a slip is expected there. That confirmation takes one more step and asks for nothing else,
> and the same stop reached by navigating is one step. A stop whose delay can harm a person is one step wherever it is
> drawn, since a late stop costs more there than a mistaken one. (CC 4.5.13)

It covers a stop that signs a row and a stop that signs none. A stop that the cell leaves to one step is confirmed when
its control is `landing`, and the cell is not edited to say so. Section 7.1 states how a card marks a stop.

A write that signs no row is confirmed when it cannot be undone, as an erasure of the person's own data cannot. A stop
is confirmed or one step as CC 4.5.13 places it. No other write without a row is confirmed.

**L7. The preview is the execution.** A write that has a preview MUST be sent only while that preview is held. It MUST
send only values the preview covered. A write MAY declare `adds:`, values that the preview did not need to cover because
they do not change what is signed.

CC states what the preview is. This standard quotes it.

> Run over the transitions enabled for one person it is the queue. Run over a row before it is signed it is the preview,
> which is exact because the same function is the door. Run over a row that arrives it is the door. (CC 4.5.13)

**L8. A function of its inputs.** What is drawn MUST be decided by the card's context, locals and read outcomes, and by
nothing else. A guard MUST name only what the card declares.

**L9. Nothing declared is unreachable.** Every instance MUST be present in some reachable state. Every declared state of
a StateBlock MUST be reached. A dead control, or a dead state, is a violation.

**L10. Media is never drawn bare.** A Media instance MUST have alt text and an AI-disclosure value, or it MUST NOT be
drawn. The disclosure comes from CC 3.4.14. The alt text has no source in the Constitution.

**L11. An answer is about its question.** A read's answer, and a preview, MUST be held only while every input they were
taken over has the value it had when they were asked. Changing an input MUST drop them. An answer for an older question
MUST NOT be drawn.

**L12. Shown is sent.** A write MUST be sent only from something the person answered: the confirm of a ConfirmSheet, or
an Action. At that moment every value it sends MUST be drawn.

A Field or Choice that is present and bound to a value draws it. So does a sheet or Action that lists it under `shows:`.
A Field under an open sheet counts as drawn. A write MUST NOT be issued from the branches of another write's answer.

A write in flight MUST be sent at the press that starts it, and every value it sends MUST be drawn at that press. L12 is
not asked of it again while it runs, so an upload MAY show its own file name. It MUST NOT send, or draw as sent, a value
changed after the press.

**L13. Stop is an exit.** A write in flight MAY carry one Action, its Stop. The Stop MUST be present only while the
write is `pending`. Stop MUST take one step, with no sheet in front of it, as the quoted rule of L6 requires of an exit.

The card MUST state what a Stop leaves: `nothing`, `remain` for rows already admitted, or the withdraw that follows. No
act or effect other than its Stop MAY end a write that is pending.

**L14. No dead end.** A reachable state is a dead end when no act changes anything in it, no Action that leaves is
present, and it does not match the card's `terminal:` guard. `terminal:` is an optional key of `csd:inputs`. It MUST be
given with `terminal_why:`, which names the line of the card that says the end is meant. A bare `terminal:` MUST fail,
and so MUST `terminal_why:` without it. A card ends in a state on purpose when a circle has nothing to show, or when a
finished wizard is taken over by the shell.

A checker MUST count the dead ends of each card. The count MUST only fall, and the record MUST fail in both directions:
a card that gains a dead end fails with one example state, and a card that loses one MUST re-record. A card explored in
parts is not counted. A dead end that the card does not mean is a mismatch between card and code, to fix and not to
record. A model checker that runs with deadlock checking off cannot see it, so the explorer's own count holds it.

**L15. A declared order.** An instance MAY declare `before:`, naming another instance of the same card (Section 7.2).
Where both are present, the first MUST be drawn before the second in reading order. Reading order is the order in which
the layout presents its parts to a reader of the locale, whether or not a part is scrolled into view. Where an instance
is drawn once per element, the order binds each of its elements.

The card model has no layout, so no exploration of a card holds this law. A runner MUST fail a step in which both are
on screen and the second precedes the first. A checker MUST fail a `before:` that names no instance of the card, or
names its own. It MUST fail an order that runs in a circle, and a pair that no reachable state draws together.

### 6.1 Where the laws come from (informative)

The laws sort by how much of each CC's work carries. A pass carries no more than this.

- **Carried and proved:** L6, by CC `formal/event_lifecycle` for one abstract family (`confirm_is_lookup`,
  `widening_is_confirmed`, `no_way_back_is_confirmed`, `exit_is_one_step`) and the `confirm` and `undo` cells. CC
  `formal/screen` holds the reading from `entered_at` over the tables.
- **Half carried:** L7. `preview_is_execution` proves that the view previewed is the view the door produces. The held
  preview and the values sent are this standard's own.
- **Carried in part:** L5 (`queue_sound`, `queue_complete`, `door_is_queue`, `stranger_sees_nothing`,
  `refused_previews_nothing`, and `option.available` in `choice_item.cddl`); L3 and L4 (`fact.provenance` in
  `choice_item.cddl`, `kind` in `view.cddl`; the read-outcome half has no CC source); L10 (CC 3.4.14 and CC 3.3.13).
- **Data, no theorem:** L12. `answer.shown_digest` binds an answer to the item served. "Every value sent is drawn" is
  this standard's claim.
- **Method:** L1, L2, L8, L9 and L11. No promise requires them. L11 makes L7 and L12 mean anything on a screen, and
  `shown_digest` is its natural anchor.
- **Registry:** L13, with the write-in-flight laws, held by CC `formal/screen` over writes in flight. The write that
  signs no row, and a stop with its placement, are held by the same model. A write that signs no row has no cell of the
  transition table. The same model holds what a pill names (L6), a read asked again and the entry a refusal takes (L3).
- **Checker-held:** L14. It has no source in the Constitution, and the registry does not list it.
- **Runner-held:** L15. It has no source in the Constitution. The card model has no layout, so a runner holds the order
  on the drawn screen, and a checker holds only that the declaration is well formed.

This standard does not compose CC's kernel with the card model. A card MUST NOT claim that anything checks one against
the other.

### 6.2 The breaks a card MUST NOT make

CC's screen model names breaks that a card MUST NOT make, in the registry under `model.breaks`. A checker MUST refuse
each one and name it.

Six of them are breaks of a write that signs no row, or of a stop (L6).

- `rowless_irreversible_unconfirmed`: take a write that signs no row and cannot be undone in one step.
- `rowless_undoable_confirmed`: put a ConfirmSheet in front of a write that signs no row, can be undone and is not a
  stop.
- `landing_stop_unconfirmed`: take a stop that can be undone in one step where its control is drawn on a surface the
  person reaches without choosing to go to it.
- `navigated_stop_confirmed`: put a ConfirmSheet in front of a stop that can be undone when its control is reached by
  navigating.
- `harmful_delay_stop_confirmed`: put a ConfirmSheet in front of a stop whose delay can harm a person.
- `stop_confirm_asks_more`: ask for more than the one step in the confirmation of a stop, such as a reason, a typed word
  or a wait.

Eight of them are breaks of where a write is entered (L6).

- `row_entry_undrawn`: read a row that does not draw its scope as a surface at that scope, for a write drawn on it or
  for a thing chosen on it.
- `carried_as_row_entry`: read a write that sends something chosen or entered off a row, or that a DestinationPicker
  places, as entered at that row's scope.
- `pick_as_entry`: read a write as entered at the scope a DestinationPicker chose.
- `opened_as_entry`: read a share or a forward as entered at a destination opened after the thing was chosen.
- `list_as_undeclared`: read a write on a surface opened in no one circle as one that declares no `entered_at`, so that
  a row placed at `self` is confirmed.
- `group_ignored`: read a scope by its circle alone, so that a row placed in another group of the same circle does not
  widen.
- `commons_one_scope`: read the three scopes of the Commons as one scope, so that a row placed at `species` or
  `biosphere` from a surface at `federation` does not widen.
- `addressed_as_self`: read a row addressed to one recipient as placed at `self` alone, so that it does not widen.

One is a break of what a ScopePill draws (L6).

- `pill_folds_commons`: draw the pill of `federation` on a row placed at `species` or `biosphere`.

Three are breaks of a read asked again (L3).

- `reread_as_loading`: draw `loading` while a read that holds an answer or a failure is asked again.
- `stale_unmarked`: draw a held answer whose last re-read got no answer without `freshness`.
- `freshness_kept`: keep `freshness` drawn once a re-read is answered.

One is a break of the entry a refusal takes (L3).

- `refusal_remedy_crossed`: take the entry of one listed reason id for a refusal that carries another id or none.

## 7. The blocks

### 7.1 `csd:inputs`

```yaml
context: [window]
local:
  cohort_key:  {type: text}
  action:      {type: enum, values: [raise, dismiss]}
  lifting:     {type: bool, lives_while: "has_objections or dry_run = taken"}
reads:
  standing:
    via: {verb: GET, path: /v1/things/standing}
    of: [cohort_key, action]        # the inputs the question is asked over (L11)
    carries:
      kind: {type: enum, values: [listed, refused, not_here], keyed_on: reason_id, served_by: agent}
    where:                          # what the node can send, with the server source it was read from
      - {guard: "standing.kind = listed or standing.kind = refused", source: <server source locator>}
previews:
  dry_run: {covers: [cohort_key, action], lives_while: "standing != ok or has_objections"}
writes:
  dismiss:
    via: {verb: POST, path: /v1/things/dismissals}
    sends: [cohort_key, action]
    adds: [cosigners]
    previewed_by: dry_run
    row: {family: "example:{state}", verb: attest, scope: community}
    entered_at: circle
    confirm: true
    refusals: [example.already_dismissed]    # the refusals this card draws apart (L3)
  add:
    row: {family: "example:{version}", verb: attest, scope: circle}
    entered_at: circle
    confirm: false
    in_flight: true                          # pending from the press, then done or failed
    stop: {by: add_cancel, leaves: nothing}  # its Stop, and what a Stop leaves (L13)
    observed_by: added                       # the read where its row shows afterwards
defs: {has_objections: "standing = ok and standing.kind = listed"}
terminal: "standing = ok and standing.kind = refused"   # an end the card means (L14)
terminal_why: "<the line of the card that says this end is meant>"
```

`context` lists the context keys this screen reads. `of:` names the inputs a read's answer is taken over. `lives_while`
returns a value held by an undrawn part to its initial value when the guard is false. A guard MAY name a write in flight
and compare it with `idle`, `pending`, `failed` or `done`. `observed_by:` is exported for a join and checks nothing.

**Rows.** Every write MUST declare `confirm:` and `row:`. A row names its family, its verb, and its `scope:`. The family
MUST resolve in the pinned namespace registry. The verb MUST be one of the registry's write verbs. The scope MUST be one
of the seven values of `cohort_scope`, the context `circle`, an enum local whose values are all among the seven, or
`item`. `item` is the scope of the item of the row the write is drawn on (L6), and only a write drawn on a row MAY place
its row there. An `entered_at` MUST be one circle, the context `circle`, or `item` where L6 allows it. A checker MUST
read `item` as equal to `item` alone. The door judges a row at one scope. `row: null` is for a write that puts no row on
the node, and it MUST say so.

A row addressed to one recipient states `scope: self` and `addressed: true`. Where its cell's `when` is `if_widens`,
the write MUST be `confirm: true`, as L6 reads an addressed row.

**Confirmed by a step, or by a held answer.** L6 says that a write which widens or has no way back is confirmed. A
ConfirmSheet usually confirms it, and `confirm: true` says so. A ruling MAY confirm a write another way, and the card
MUST say which. `confirm: step` is a write whose Action is the signing act and which draws what it does beside it.
`confirm: held` is an answer given at an earlier step, held, and signed by a later Action once an outcome stands. Both
MUST carry `confirmed_at:`.

```yaml
mint:     {row: {...}, confirm: step,
           confirmed_at: {instance: next_step, cost: step_facts, ruling: "<citation>"}}
announce: {row: {...}, confirm: held,
           confirmed_at: {instance: ask_choice, local: ask, cost: ask_cost,
                          after: {local: claim_result, value: done}, ruling: "<citation>",
                          preselected: {ruling: "<citation>", off_text: ask_off_cost}}}
```

`instance` names the signing Action (`step`) or the Choice that asks (`held`). `cost` names the instance that draws what
the write does. `ruling` is a citation and MUST NOT be blank. `local` (`held`) is what the Choice binds, and `after`
(`held`) is the outcome that MUST stand before the write is sent. A checker MUST fail when any of these holds.

- `instance`, `cost` or `off_text` is not an instance of the card.
- A `step` write is issued by any Action but its named one, or a ConfirmSheet also stands in front of it.
- In a reachable state the cost of a `step` write is not drawn where the write can be sent, or the question of a `held`
  write is drawn without its cost.
- A `held` write can be sent while `after` does not hold, or while its local is unanswered.
- The held local starts answered (an enum whose initial value is not `unanswered`, `none`, `unset` or `blank`, or a bool
  that starts true) and `preselected` gives no `ruling` and no `off_text` instance. `off_text` draws what the other
  answer costs, wherever the question is drawn.

A card with neither mode is not affected. A card explored in parts is not checked for either mode.

**A write that signs no row, and a stop.** A write with `row: null` declares `way_back: none` when it cannot be undone,
as an erasure of the person's own data cannot. A write is a stop when it declares `reach:`. `reach: landing` says that
its control is drawn on a surface the person reaches without choosing to go to it: the opening surface, or anything that
persists across surfaces (a bar, a widget, a notification action, a lock-screen control). `reach: navigated` says
otherwise. A stop declares `delay_harms: true` when a delay in it can harm a person. The cell of
manifests/transitions.json does not change for a stop, and the law reads the cell and the placement. A stop that can be
undone is confirmed when it is `landing` and takes one step when it is `navigated`. A stop that declares `delay_harms:
true` takes one step wherever it is drawn. A stop that cannot be undone and does not declare `delay_harms` is confirmed.
The confirmation of a stop is a ConfirmSheet that asks for nothing else: no reason, no typed word, no wait. A write that
is not a stop, has `row: null` and `way_back: none` MUST have `confirm: true`. A write that is not a stop, has `row:
null` and no `way_back: none` MUST NOT be confirmed in any mode (`true`, `step` or `held`). A `way_back` on a write that
signs a row MUST fail, because the cell decides there. No verb of manifests/transitions.json is a stop verb, so a
checker cannot know that a write is a stop unless the card says so, and a stop that declares no `reach` is not checked.
The Stop of a write in flight is one step as L13 says, and `reach` does not govern it.

A checker MUST fail on each of these.

- A stop that can be undone, is `landing` and does not declare `delay_harms`, with no confirm.
- A stop that can be undone and is `navigated`, with a confirm.
- A stop that declares `delay_harms: true`, with a confirm.
- A confirm of a stop that asks for more than one step: a Field or Choice drawn with its sheet, or a wait.
- A `reach` that is not `landing` or `navigated`, a `delay_harms` that is not `true`, or a `delay_harms` with no
  `reach`.

A checker MAY record a confirmed write that signs no row and is under question, with its reason, by card and write. An
entry MAY only be deleted, and one that the card does not need MUST fail as stale.

**`via:`.** A read or a write MAY say which route it is. `via: local` says a read is no route. When `via` is a route,
the pair MUST be one the client's route map has. A checker SHOULD record each read and write with no `via` by name, per
card. A name the record does not hold MUST fail, and the record MUST only shrink.

A read that the code does not make, because the route is not built, MUST say `via: none` and `gap: <id>`, the id of an
entry in the same card's `csd:code_gaps`. A checker MUST fail on each of these.

- `via: none` with no `gap:`.
- A `gap:` that is not in the card's gaps. The gap closed, so the read has a route and `via:` MUST name it.
- A member with a real `via:` that still names a `gap:`.
- A write with `via: none`, because a write is a call.

Such a read leaves the count of members with no `via`.

**Refusals are keyed on a reason id.** Every enum member whose value is `refused` MUST name, with `keyed_on:`, the
member of the node's answer that carries its machine-readable id. That is `keyed_on: reason_id`, or `keyed_on: error`
where the answer is `{error: "<id>", reason: ...}`. The value is one identifier. A `keyed_on:` with no value, or with
prose, MUST fail.

That the named member is a stable id, and not prose, is the author's claim, and a checker cannot verify it. A refusal
worded from exception text, with no id member, stays non-compliant. A checker MAY record members that predate the rule,
by name per card, as a ratchet both ways.

**A bare 404.** A `refused` value MUST NOT describe a bare 404, an unmounted route or an answer with no reason. A bare
404 is its own enum value, such as `not_served` or `not_here`. A checker MUST require one of two backings, read from the
block and not from prose.

- A `csd:code_gaps` entry that names the member: the route is expected and missing.
- `served_by: <host>[@<edition>]` on the member: the route is another host's, so this host's 404 is the right answer.

A route the node is expected to serve and does not is a defect. It is never a state of the model. The value's spelling
is the card's, and it is not the edition answer of Section 9.4, even where the two share a word.

A checker MUST read enum members from the block as flow mappings, which MAY span lines. An enum it cannot read MUST fail
loudly as unparsed and MUST NOT be skipped.

**A bool that means the route is absent.** A read's outcome enum cannot see a second answer hidden in a carried bool. A
checker cannot tell a property of the list from a statement about the route, so it MUST NOT guess. Every carried bool of
a read that appears in a guard together with `R = ok` MUST say which it is, in its own mapping.

- `facet: data` says the bool is a property of what the node sent. It MUST NOT gate the read's own `refused`: a guard `R
  = ok and R.b and R.refused` is a route-absent flag in disguise.
- `absent_route: true` says that the answer means the route is absent. It is the bare 404 as a bool, and it owes
  `served_by:` or a `csd:code_gaps` entry that names the member.

An unclassified bool MUST fail. A checker MAY record those not yet classified, by name, as a ratchet both ways. The
classification is the author's claim. The check is that none is left unsaid, and that the one structural tell is
refused.

**Three outcomes (L3).** Every write whose `via` is not a GET or `local`, or has none, MUST say what happens when it is
applied, refused and unknown. Each `issue:` of it MUST carry `on_ok` (applied), `on_refused` (the node answered no,
drawn with its reason id) and `on_fail` (unknown: no readable answer, such as a timeout, never drawn as a refusal).
`on_fail` MUST `ask:` a read again, so the screen re-reads what it may have written, and that read MUST be
`observed_by:` when the write names one. A write that no act or sheet issues MUST fail. A checker MAY record writes that
lack outcomes, by name per card, and the record MUST only shrink.

**The kinds of a write's answer.** A 2xx that the card draws as different lines, by what the node says it was, is
declared on the write: `answers: [user, node]`. Its `on_ok` is then a mapping with exactly one entry per kind, `on_ok:
{user: [...], node: [...]}`. A plain list, a missing kind, an extra kind, or a mapping on a write that declares no
`answers:` MUST fail. A checker MUST explore each kind as its own branch, so that a line drawn for one kind is reached
by it. `refused` and `failed` are not kinds. A read has no such member: what a read's answer tells apart is a `carries:`
enum.

**The refusals a card draws apart.** A write MAY list `refusals: [id, ...]`, the reason ids whose refusals the card
draws differently. Its `on_refused` is then a mapping with exactly one entry per listed id and one entry `other`:
`on_refused: {example.already_dismissed: [...], other: [...]}`. A plain list, a missing id, an extra id or a missing
`other` MUST fail there, and so MUST a mapping on a write that lists no `refusals:`. A checker MUST explore each entry
as its own branch. A node can send an id that the card does not list, and `other` is its entry, as it is for a refusal
that carries no id. That a listed id is one the node sends is the author's claim, as `keyed_on:` is. A preview MAY list
`refusals:` too, and the `on_refused` of its `call` then takes the same shape.

A re-read of a read that nothing draws is not a re-read. When every read an `on_fail` asks is one that nothing draws,
the same `on_fail` MUST also `set:` a local that a line of the view shows, such as a "not confirmed" line.

A checker MAY give no status to a read that nothing observes. Such a read carries no values, is taken over no input, has
no `where:`, and nothing in the card names it except an `ask:` or a `drop:` of it and a write's `observed_by:`. The
`ask:` stays, and L3 still demands it. A checker that does so MUST re-check each such read against the parsed model. It
MUST fail with L9 when the read carries or is taken over a value, appears in a compiled guard, or is drawn from or sent
by an instance or a write.

**A completion several cards share.** When two cards end in the same chain, the chain MAY be its own card, explored for
every valuation of what it takes. A card that hands off passes one valuation, so what holds in the chain holds for each.
Neither card carries the product of the other's states. The interface is declared on both sides in `csd:inputs`.

```yaml
hands_off: {card: <chain card>, context: {mode: agent}, passes: [band, announce]}   # the card that hands off
takes: [band, announce]                                                             # the chain
cited_by: {<card>: {mode: agent}, <other card>: {mode: node}}                       # the chain
```

A checker MUST fail on each of these.

- A hand-off names a card that is not checked, or one that does not cite it back with the same context.
- A context key or value is not the registry's.
- `passes` and `takes` differ, a passed name is not a local of the card that hands off, or it has other values than the
  chain's.
- The chain cites a card that does not hand off to it, or `takes` names something that is not a local of the chain.

A held write that lives in the chain, and whose question is asked in the card that hands off, says `confirmed_at: {card:
<that card>, instance, local, cost, after, ruling, ...}`. A checker MUST then require, on the card that hands off, that
the asking instance, its cost and its off text exist, that the Choice binds the local, and that the card passes that
local. It MUST require that a preselected local has its ruling and off text, and that in every reachable state where the
question is drawn its cost and off text are drawn too.

In the chain, a local that it takes starts free. The explorer starts from every valuation of the taken locals, as it
does from every context value, so a row or Action that exists for one valuation is reachable (L9). A write that sends a
taken local needs no binder in the chain, because the card that hands off drew it (L12) and the checker requires that
card to bind each passed local. A taken local with `lives_while` starts normalised. The state count is the sum over
valuations. It is judged against the budget, and not against what one part may hold. That a passed local is final at the
hand-off is not checked.

### 7.2 `csd:view`

```yaml
source: [<the locators of the source files that draw the card>]
instances:
  - id: standing
    primitive: StateBlock
    of: standing
    states:
      loading: "standing = pending"
      error:   "standing = failed"
      refused: "standing = ok and standing.refused"
  - {id: price, primitive: Metric, of: standing, shown: "standing = ok and standing.prices", sent: standing.prices}
  - id: raise
    primitive: ConfirmSheet
    while: "standing = ok and raise_grounds != blank"
    shows: [action, cohort_key]
    confirm:
      - issue: raise
        on_ok:      [{set: {raise_grounds: blank}}, {ask: standing}]
        on_refused: [{set: {result: answer}}]
        on_fail:    [{set: {write_error: true}}]
```

Every instance has `present:` and its default is always. A Field or Choice names the local `var:` it edits. A Metric
names `shown:` and what MUST have been `sent:`. A ConfirmSheet names the guard it stays open `while:` and what its
confirm does. A ConfirmSheet or Action that sends a write lists under `shows:` the sent values it draws itself.

A StateBlock MUST give one guard per state. L2 requires that exactly one holds in every reachable state. It gives no
guard for `freshness`: the slot is drawn while the read's held answer is stale, and at no other time (L3).

An instance MAY declare `before: <instance>`, the id of another instance of the same card (L15).

### 7.3 `csd:acts`

```yaml
acts:
  - {id: read, enabled: "question_filled and standing != pending", reason: null, effect: [{ask: standing}]}
  - {id: dismiss_submit, per: objection, present: "lifting and has_objections",
     enabled: "dry_run = taken", reason: example.dismiss_gate, effect: [{open: dismiss}]}
```

An act is an Action plus a transition. `reason:` is the localization key drawn while the act is disabled. The key MUST
exist in the client's source-language bundle.

### 7.4 Guards and effects

A guard is `a = v`, `a != v`, `a in [v, w]` or a bare bool name, joined by `and`, `or`, `not` and parentheses. A checker
MUST parse it into a tree. It MUST NOT hand a guard to an interpreter as written.

| effect | does |
|---|---|
| `set` | give a bool or enum local a value, or blank a text |
| `toggle` | flip a bool |
| `ask` | start a read; the old answer is dropped first |
| `reask` | start a read again over the same inputs; the read keeps its outcome until a new answer lands (Section 4.4) |
| `call` | ask the node for a preview, with `on_ok`, `on_refused` and `on_fail` |
| `drop` | let go of a read, a preview, a local value, or a write in flight |
| `open` | open a ConfirmSheet |
| `issue` | send a write, from a sheet's confirm when it is confirmed, else from an Action |
| `leave` | leave the screen |

A node-reaching effect that declares no `on_refused` claims that a refusal leaves the screen exactly as an answer does.
That branch is then not explored. It is the card's claim that it cannot differ.

### 7.5 `csd:model`

A card cites the formal model. It never retypes it.

```yaml csd:model
- act: 'example:{version} attest'
  roles: 'owner self'
  policy: 'selfAct'
  confirm: 'true'
- var: contact.state
  states: 'none requested contacts'
  code: <locator of implementation files>
  code.none: '<pattern the code shows for this state>'
```

A checker MUST compare each entry with the pinned model. A modelled state the card leaves out MUST fail. A signer,
policy or confirm that differs MUST fail. A state with no `code` match MUST be a declared gap with `model:
<var>.<state>`.

A card MUST NOT state in prose a count, a signer or a list of states that the model holds. Such a literal is the drift
to avoid. A quorum is written "a strict majority of the standing roster", and N and m are read from the node.

When the card and the model disagree, the card MUST follow the model. When the model and another source disagree, the
card MUST record it and tell CC's owner. The card MUST cite the model as pinned until CC moves.

### 7.6 `csd:code_gaps`

```yaml csd:code_gaps
- id: <slug>
  card: '<what the card says>'
  code: '<what the code does>'
  where: <locator of the source file or glob>
  open_while: '<pattern found in where while the gap is open>'
  model: <var>.<state>             # optional
  blocked_on: <tracker reference>  # optional
  owner: <who closes it>           # optional
  decides: <who decides>           # optional
  asked: <YYYY-MM-DD>              # optional
```

A card MUST declare every mismatch between itself and the code, in the same change that creates it. An entry has exactly
one of `open_while` or `open_until`. The first is a pattern found in `where` while the gap is open. The second is a
pattern that is not found while it is open.

A checker MUST fail when the pattern shows the gap closed and the entry remains. Closing a gap means deleting its entry,
and any "code lags" prose, in the change that closes it. An author MUST NOT close a gap by weakening its pattern. A
reviewer SHOULD check this, since no checker can.

An open gap on a day-one card (Section 3.3) that waits on a question MUST name a tracked reference in `blocked_on`, such
as an issue reference or a row of a register of blocked work. Otherwise it MUST carry `decides:`, who decides, and
`asked:`, the date the question was asked, and a date MUST read `YYYY-MM-DD`. A checker SHOULD print how many gaps are
open on day-one cards, so that a declared gap there is visible and not silently green. An unknown key MUST fail. The
card explorer does not hold the rules of this paragraph. A separate check of gaps does.



### 7.7 Open questions

An open question stays open in the card, and names who decides it. The card describes the ruling and not a guess at it.
A gap that waits on an open question is handled in Section 9.8.

### 7.8 `csd:parts`

A screen with several parts that share no variable pays for the product of their states when the sum is what matters. A
card over its budget MAY declare the split.

```yaml csd:parts
crossings: [group_key, rung]
parts:
  ladder: {inputs: [rung, sheet], instances: [review_deadmit]}
  form:   {inputs: [group_key],   instances: [file]}
```

Each part is the card cut down to its inputs, instances and acts, and is explored alone with every law checked. The
budget applies to the largest part. A checker MUST fail, naming the part and the name, when any of these holds.

- A part, input or instance is unknown, or an input or instance is in no part.
- An input is in two parts and is not a declared crossing, or a crossing is not a local, a context key or a read.
- A part reads a crossing it does not list, or reads what lives in another part.
- A write is not in the part of the Fields and Choices that draw what it sends.
- An answer taken over a local crossing is not in the part of every element that changes that local.
- On a card that reads `circle`, a write that says `entered_at` is not in the part of `circle`.
- The open-sheet slot is not listed as an input of exactly one part.
- A part reaches an item only through a free step, or is over the budget.

A free step stands for a change made outside the part. It MUST NOT satisfy L12. Laws L1 to L8 and L10 to L13 hold in the
whole if they hold in every part with crossings free. L9 holds in the whole if it holds in every part without free
steps. The split does not compute the whole card's states. A checker SHOULD derive the finest split that needs no free
step.

### 7.9 The flow and the UI language

The flow is the executable half of a card. It is a narrowing of one language, with one way to say each thing.

```yaml
flow: <id>                        # MUST match the card's Flow line
title: <text>
client: ">=X.Y.Z"
steps:
  - step_id: open_card            # unique within the flow
    title: <text>
    requires:                     # what must be true BEFORE
      screen: <Screen>
      visible: [<tag>]
    do:                           # interactions, in order
      - click: <tag>
    expect:                       # what must be true AFTER
      screen: <Screen>
      visible: [<tag>]
```

**Conditions.**

| key | meaning |
|---|---|
| `screen: Name` | the client answers exactly this screen |
| `visible: [tags]` | every tag is on screen, not merely drawn once |
| `absent: [tags]` | no tag is on screen |
| `text: {tag: substr}` | the element's text contains it |
| `state: populated\|empty\|loading\|error` | the surface is in that state |
| `count: {of: <glob>, eq\|min\|max: N}` | how many elements match |
| `number: {tag: {min, max, eq}}` | the text parses as a number in range |
| `matches: {tag: <regex>}` | an anchored regex over the text |
| `one_of: {tag: [a, b]}` | membership in a closed set |
| `each: {of: <glob>, <predicate>}` | the predicate holds for every match |
| `relation: {left, op, right\|of}` | `op` is `eq`, `ne`, `lt`, `lte`, `gt`, `gte`, `min_of`, `max_of` or `sum_of` |

`screen` alone is never enough, since a screen that renders its shell and none of its content still answers. `visible`
means on screen, because the set of elements ever drawn lists them all.

**Actions.** `click: tag`, `input: {tag: text}`, `scroll_to: tag` and `wait: tag`. An entry MUST carry exactly one verb.
The runner scrolls on its own when an element is drawn but off screen, and SHOULD report what each scroll did.

**Rules.** Each is a load error.

- An unknown key MUST fail, since a typo would otherwise assert nothing and pass.
- A step with neither `do` nor `expect` MUST be refused, and a `step_id` MUST be unique.
- A predicate MUST name tags that the card declares. A glob that matches nothing MUST fail the step, not pass it
  vacuously.
- `relation` operands MUST be family ids, not tags, since the meaning travels with the family. `number` MUST refuse
  non-numeric text and MUST NOT read a missing value as zero.
- A predicate MUST NOT be satisfied by absence. `count: {eq: 0}` is legal only against an explicit `state: empty`.
- Absent means false. A step MAY be `optional_step`. It MUST still assert everything when its preconditions hold, and it
  is reported SKIPPED, loudly, when they do not.
- A tag nobody has confirmed MUST NOT appear in a flow. The step is written in a comment with a placeholder, and the
  question is asked.

**One artifact, two readers.** The flow block in a card MUST be byte-identical to the file named on its Flow line. A
checker MUST diff them in both directions: every card names a flow file that exists, every flow file is embedded by
exactly one card, and the flow's id equals the card's slug. A screen reorder then cannot land without its flow and its
card.

**Results.** For each step the runner MUST emit three things.

- A console line: `[OK]` with the condition that held, or `[FAIL]` naming the phase, the predicate, and the tags on
  screen and drivable now.
- A screenshot, rendered in a gallery.
- A row in a per-flow report: status, phase, detail, duration and the drivable set.

A failed precondition is reported as "cannot start", since "cannot start here" and "this element is broken" have
different owners. The hop to the starting screen is the runner's, not the flow's. A card states the platforms the flow
MUST pass on.

## 8. Topology: what the node holds when a test looks

A flow runs against a node. The card says what that node MUST hold when the test looks, in the vocabulary of CC's
topology.

### 8.1 The layers

A topology is a typed declaration, written from the root down. Its layers are `roots`, `canonicals`, `nodes`, `persons`,
`relations`, `actor` and `negatives`. CC's `manifests/topology_vocabulary.json` defines the atoms and the words of each.

```yaml csd:topology
roots:      [{id: R, kind: key, holders: 1, custody: software_test, lifecycle: active}]
nodes:      [{id: A, dials: [C], accepts: R, announced: true},
             {id: B, dials: [C, A], accepts: R, announced: true}]
persons:    [{id: alice, owns: [A], accepts: R}, {id: bob, owns: [B], accepts: R}]
relations:  [{rel: peered, between: [A, B]},
             {rel: room, id: pair, kind: pair, members: [alice, bob], keyed: true}]
actor:      {person: alice, device: A}
negatives:  [{check: cannot_list_room, person: eve, room: pair}]
checks:     [{layer: roots, cc: [CC 3.2], proves: "one software key root, active"},
             {layer: client_ui, steps: [open_card]}]
```

The vocabulary is CC's `manifests/topology_vocabulary.json`, and the typing rules are the node harness's. A card MUST
NOT invent a word that the vocabulary lacks. A word the vocabulary lacks is an open question for CC, kept in the card.

A card whose flow creates the state its topology assumes SHOULD say so with `pre:` and `post:`. The vocabulary for these
is not fixed.

### 8.2 `csd:tests`

A card MAY instead reference a catalogue entry of the vocabulary: `topology: <entry id>`, the `catalogue_version`, and
per test the atoms `at: [<atom>, ...]`. The version MUST equal the vocabulary's and every atom MUST resolve in its
`atoms`. A checker MUST fail on an unknown atom or a stale version. CC's `manifests/csd4_chain.json` states the chain
from the formal models to the atoms and entries.

### 8.3 Coverage gates `testable`

A flow MUST NOT advance to `testable` while its fixture's topology is smaller than its card's on any layer. The fixture
declares what it builds, in the same vocabulary. A checker MUST require the card's block to embed in the fixture's on
every layer.

| layer | embedding |
|---|---|
| `roots` | by `(kind, custody, lifecycle)`, as a multiset |
| `canonicals` | by count |
| `nodes` | an injective map by id that preserves `accepts`, `announced` and `dials` as a subset |
| `persons` | the same, with the number of nodes owned at most the fixture's |
| `relations`, `negatives` | every card row present in the fixture, with `keyed`, `min` and `require` at least the card's |

Ids are the fixture's ids. No isomorphism search is needed. Whether a topology is realisable stays the harness's. The
checker's duty is coverage, and it needs no build.

A failure MUST name the layer and the row, first layer first, in dependency order. For example: "relations: the card
declares a room with `keyed: true` and the fixture provides `keyed: false`".


### 8.4 What a runner does with the builder

The harness that builds the topology asserts each layer and names the first that does not hold. The runner MUST refuse
to start a flow unless that verdict is PASS. It MUST report the first failing layer, with its evidence, as the flow's
`cannot-start` reason. The runner asserts only the `client_ui` layer.

A relation that the declaration marks `require: false` is observed, not proven. A step that goes green over it MUST be
reported as `observed`. A green step over an unproven layer MUST be visible in the report.

### 8.5 Nodes the harness did not start

A runner MAY attach to a node it did not start. That node's dial set is fixed at boot, so a harness node MUST dial it
and never the reverse. It cannot accept a root that only a test build honours, so the declaration MUST say `accepts:
none` and mark the dependent relations `require: false`. The layer is then observed and not proven. A node whose log the
runner cannot read gives no evidence, and the report MUST say "no log".

### 8.6 Values

A harness MAY hand a flow values, substituted as `${NAME}`. Values SHOULD be keyed by declared ids, upper-cased, such as
`PERSON_BOB_OWNER_KEY_ID`. A positional alias SHOULD be only an alias, since a reordered list hands the flow the wrong
person without error. A value absent at run time MUST fail the step and quote the fixture's reason.

### 8.7 What a red carries

A failure line MUST name the layer that produced it, the Constitution clause the assertion stands on, and the field the
tag draws.

```
[fail] <card> <flow> > <step> (<phase>) layer=<layer>[/<rel>] cc=<clause[,...]> ceg=<field> tag=<tag> - <means>; evidence: <node>: <line>
```

A red without a `layer` is a defect in the reporter. A step MAY carry `cc:`, a list of clause ids matching `^CC
\d+(\.\d+)+$`, defaulting to the union of the `cc:` of the `shows` rows whose tags its `expect:` names. A `shows` row
MAY carry `cc:`, REQUIRED from `testable` on every row that a flow asserts.

### 8.8 Cases, and the tests that cover them

A **case** is one outcome of one member that a Behavioural card declares. It is one of these.

- Each outcome value of a local named `result`, or ending in `_result`.
- A read's `ok` and `failed`.
- Each value of a carried enum that holds an outcome word, such as `refused`, `failed`, `not_served`, `not_here`,
  `done`, `recorded`, `applied` or `offered`.
- A write's `done`, `refused` and `failed`, and one case per kind of a write that declares `answers:`.
- For a write that lists `refusals:`, one case per listed id and one for `other`, in place of its `refused`.

A member MAY list `reasons: [id, ...]`, which adds a case `member=refused:<id>` for each id. The cases of a write that
lists `refusals:` are written `<write>=refused:<id>` and `<write>=refused:other`, and an id that both keys list is one
case. A case is written `<card> <member>=<outcome>`. Its entry says its kind, whether a confirm comes first, and the
view tags that a `present:` or `shown:` guard draws for it. That list is syntactic, so it MAY over-approximate, and it
is empty where no guard names the outcome. A checker MUST fail when the committed list of cases is not what the cards
generate. A chain card (Section 7.1) contributes each of its cases once per card that cites it, with the context in the
case id.

A test covers a case with one comment line that names it, `csd-case: <case>`. A marker that names a case that no card
declares MUST fail, because the test claims something the card does not say. A malformed marker MUST fail, and so MUST a
file where `csd-case:` occurs and nothing parses. A declared case with no marker is debt. A checker MUST hold it as a
ratchet in both directions, by name, and SHOULD print the uncovered count of each day-one card first. A test failure is
therefore a failure of the card. The card explorer lists the cases, and a second check reads the markers.

## 9. The evidence profile (HSL)

**This section is a profile that is designed and not yet checked by any implementation.** No checker answers its tokens.
No vector exists for them. The HSL draft it cites is itself not frozen. A card MUST NOT claim that a checker holds a
claim of this section until one does. Every duty below applies to an Evidence card only.

### 9.1 Purpose and dependency

A card makes claims about routes, about a stage, and about a run. A claim is true of one server edition and may be false
of another. This profile states each claim under the edition it was made under, and refuses to read evidence from
another.

The profile uses HSL, `draft-moore-ciris-hsl-00`, spec `ciris/hsl/0`. It cites HSL sections and does not copy them. The
server edition is an HSL cut of kind `policy` (HSL 4.2, 5.6). The expected outcomes of a run are a stake (HSL 4.5,
5.12). A run is modelled on a certificate of basis `realised` (HSL 4.4). A checker's answer is `holds`, `pending` or
`fails` (HSL 6).

These rules are this profile's own, and HSL does not state them. They are a cut on every item of evidence, an answer for
every route, a reason id on a refusal, a stage per edition, a gap that blocks `testable`, and exactly one branch read
per step.

### 9.2 The edition is a cut

An Evidence card MUST state each server edition as a cut of kind `policy`. HSL Section 5.6 says that kind owes a
`version` and a `definition` with a digest. The cut statement carries the members HSL 4.2 requires.

The cut's `definition` SHOULD be the route list the server publishes, and the digest SHOULD be the SHA-256 of its bytes.
No server publishes such a list today, and asking for one is an open question for the server's owner. The canonical form
below is proposed.

- The file is UTF-8, with LF line endings.
- Each line is `VERB<TAB>/path/{param}`, with no comment lines.
- Lines are sorted bytewise, and the file has no trailing blank line.

A reader SHOULD accept only the published form, and MUST NOT normalise a file before it digests it.

```yaml csd:evidence
cuts:
  - spec: ciris/hsl/0
    statement: cut
    id: edition.example
    name: 'Example edition'
    plain: 'The routes the example server edition lists.'
    kind: policy
    version: "<the edition word the server publishes>"
    definition:
      path: <route list>
      digest: {alg: sha-256, value: "<64 lower-case hexadecimal digits>"}
```

A checker MUST compare the digest it computes over the list with the declared one. A difference MUST fail with HSL's
`evidence_digest`. A claim that names a cut id that no cut statement carries MUST fail with `cut_unresolved`.

> A claim under one cut is not evidence under another. (HSL 4.2)

### 9.3 Every claim names its cut

HSL leaves the cut of an item of evidence optional.

> An item of evidence MAY carry `cut`, the id of the cut it was taken under. (HSL 4.2)

This profile makes it REQUIRED. Every route claim, refusal claim, stage claim and run MUST carry `cut`. A claim that
names none MUST fail with HSL's `cut_missing`, since a card has no default cut. An item of evidence that names another
cut than the claim it supports MUST fail with `cut_mismatch`.

Evidence under another cut is not evidence. A route observed on one edition MUST NOT support a claim about another.

### 9.4 Each route has an answer against the cut

Every route an Evidence card cites MUST carry exactly one of three answers against its cut.

| answer | meaning |
|---|---|
| `served` | the route's `VERB<TAB>/path` is a line of the cut's route list |
| `not_served` | the list was read, and the route is not a line of it |
| `not_measured` | the list was not read for this route and this cut |

```yaml
routes:
  - {cut: edition.example, verb: GET,  path: /v1/things/{id}, answer: served}
  - {cut: edition.other,   verb: GET,  path: /v1/things/{id}, answer: not_measured}
```

A checker MUST compute `served` and `not_served` from the list, and MUST fail a card whose declared answer differs. A
path segment `{name}` matches any parameter segment. `not_measured` MUST NOT be read as `served`.

A route that is `not_measured` or `not_served` under the cut MUST NOT be driven by a flow as a success path. At
`building` and above, every route the card cites MUST be `served` under the stage's cut, or MUST appear as a declared
gap. The stage table cites this rule and does not restate it.

`served` says the route is listed. It does not say the node answers correctly. This answer is static. A bare 404 at run
time is a different fact, and Section 7.1 gives it its own read value.

### 9.5 A refusal owes a reason id

The registry's state `refused` means that the node answered and declined, with its reason token. A refusal MUST carry a
reason id, named by `keyed_on:` as Section 7.1 requires. An answer without one is not a refusal.

A route that is `not_served` under the cut is a declared gap, and MUST NOT be drawn as a designed outcome. A bare 404
from a route that the cut lists is a defect unless Section 7.1 backs it with `served_by:`.

A reason id SHOULD be one that the node's published reason ids name. CC's `manifests/refusal_tokens.tsv` lists the
Constitution's doors. No server publishes route-level reason ids, so this duty waits on that open question and MUST NOT
fail a card until they exist.

### 9.6 A run models a certificate of basis `realised`

A flow that runs on a node is a **run**. A run is modelled on an HSL certificate whose basis is `realised`. Its expected
outcomes are an HSL stake, frozen before the run. The stake's `stake.path` is the flow file as frozen, and its digest
MUST equal the file's.

```yaml csd:stake
- id: stake.example.run_one
  name: 'Example flow, first run'
  plain: 'The outcomes of each step, frozen before the run.'
  stake: {path: <flow file>, digest: {alg: sha-256, value: "<64 hex>"}}
  frozen_at: <date>
  branches:
    - {id: open_card.ok,      line: open_card, says: 'the card opens and shows the read'}
  state: not_scored
```

A step is one **line** of the stake, and each named outcome of the step is a branch of that line. A card MUST freeze its
stake before the run, and MUST NOT change it after the run. An amendment MUST be committed before the run it changes.

The flow language has one `expect:` per step and no way to name alternative outcomes. Until it has, a step has one
branch, and a refusal is a separate step. The syntax for several branches is an open question.

> `not_scored` is a legitimate state. (HSL 4.5)

A `not_scored` stake holds, and says only that a claim was frozen on a date. It MUST NOT back a run.

> If the thing is `measured`, or the certificate's basis is `realised`, the stake MUST be `scored`
> (`stake_unscored_as_measured`). (HSL 4.5)

HSL bounds the branches read per line.

> at most one per `line` (HSL 5.12)

This profile is stricter. A scored stake's `read` MUST name **exactly one branch for every line**, that is, one branch
for every step the flow declares.

- A step with no branch read has no outcome. The run MUST NOT be scored, and a checker MUST fail it with
  `run_branch_unread`.
- Two branches read for one step MUST fail with HSL's `stake_branch_unresolved`.
- A step whose observed outcome matches no named branch MUST fail with `run_outcome_unnamed`. The author MUST NOT add a
  branch after the run.
- A step that went green over a layer that was only observed (Section 8.4) MUST be reported as observed.

The run's evidence items MUST carry `cut`, and the run's report MUST be cited as evidence with a digest.

```yaml
runs: [{id: run.one, cut: edition.example, stake: stake.example.run_one, basis: realised,
        report: {path: <report file>, digest: {alg: sha-256, value: "<64 hex>"}}}]
```

HSL certificates carry a `kind`, a `for` and a `bound`. None of its five kinds names a run's pass, so this profile does
not choose one. The kind and bound of a run's certificate are an open question for the owners of HSL and of this
standard.

### 9.7 Stage is stated per edition

A stage is a claim about what is true under one edition. An Evidence card MUST state `editions:`, a map from cut id to
stage, and MUST NOT claim a stage for an edition it does not list. Its `stage:` is the stage for claims that name no
cut.

```yaml csd:stage
stage: sketched
editions:
  edition.example: building        # a stage of building or above names its cut
```

A stage MUST NOT be inferred from another edition. The requirements of Section 3.3 apply under the stage's own cut. A
card at `verified` under one edition makes no claim under another.

### 9.8 A gap on an open question blocks `testable`

A declared code gap MAY name `blocked_on: <question id>`. Such a question is open and is not a declined one. A declined
question is a field's `blocked_by` (Section 3.3).

An open question has an `id`, a `question`, `decides` (who decides) and `asked_on` (when it was asked). A gap that names
a question MUST block `testable` under every cut, and a checker MUST fail it with `gap_blocked_on_open_question`. A
question with no decider or no date MUST fail with `question_unowned`, and a `blocked_on` that names no question of the
card MUST fail with `question_unresolved`. Recording the ruling and deleting both the question and the gap lifts the
block.

### 9.9 Gate answers map to HSL

A checker's four statuses (Section 10.4) map to HSL's three answers. Every statement has one answer.

> The three answers are unchanged: **holds**, **pending**, **fails** with the sorted SET of every failing check's token.
> (HSL 6)

| checker status | HSL answer | note |
|---|---|---|
| `pass` | `holds` | means only that the checks passed over the files read |
| `unimplemented` | `pending` | never `holds`; a profile choice, since HSL's `pending` is about a cut or stake |
| `fail` | `fails` | with the sorted set of reason tokens |
| `error` | `pending` | a profile choice: a check that could not run cannot be decided from what is held |

> The compiler will check that a statement is well formed, that a certificate names what it is for, that a joint is
> stated, and that what is cited exists and hashes as stated. It will not check that the evidence supports the claim.
> (HSL 9)

A `holds` for a card therefore means that its checks passed over the files read. It MUST NOT be read as "the screen
works", "the claim is true", or "the run was observed to be right".

### 9.10 Reason tokens

This designed profile reuses HSL's tokens `cut_missing`, `cut_unresolved`, `cut_mismatch`, `evidence_digest`,
`stake_unresolved`, `stake_file_unmatched`, `stake_branch_unresolved`, `stake_state_contradicts`,
`stake_read_before_freeze` and `stake_unscored_as_measured`. It adds these.

| token | raised when |
|---|---|
| `route_answer_wrong` | a declared route answer differs from the one computed from the cut's list |
| `route_not_measured_as_served` | a flow drives, or a stage relies on, a route that is `not_measured` |
| `route_not_served_as_designed` | a route that is `not_served` is drawn as a designed outcome |
| `refusal_without_reason` | a `refused` value has no `keyed_on:` |
| `stage_without_cut` | a stage of `building` or above in `editions:` names no cut |
| `run_branch_unread` | a scored stake names no branch for a line |
| `run_outcome_unnamed` | a step's outcome matches no frozen branch |
| `gap_blocked_on_open_question` | a gap with `blocked_on` stands at `testable` or above |
| `question_unowned` | a question names no decider, or no date asked |
| `question_unresolved` | `blocked_on` names a question the card does not hold |

## 10. Conformance

### 10.1 A conforming card

A card conforms when it carries the blocks its class requires (Section 1.3), each block parses, and a conforming checker
answers `pass` over it. A Core card conforms with a single `stage:`. A card at a stage conforms at that stage when the
checks of that stage's row pass.

### 10.2 A conforming checker

A checker conforms when it does everything in this section. It MAY do more.

### 10.3 What a checker MUST do

A checker that explores a card MUST hold the laws of Section 6. When CC publishes the proposed `formal/csd/`, a checker
SHOULD also run it, so that two readings of the laws are run together.

1. **Parse every block** and validate it against the schema for its section.
2. **Fail loudly when it parses nothing** where the construct plainly exists. A card that mentions a block fence with
   none parsing MUST fail, as MUST an enumeration that yields zero entries.
3. **Fail on an unknown key** at any depth of a block.
4. **Refuse a predicate** that names an undeclared tag, or a glob that matches nothing.
5. **Check the stage** for the card's class, and for an Evidence card under each cut. Refuse an advance naming the
   missing row.
6. **Resolve every family** against the pinned registry, and each bound segment against its class.
7. **Explore every Behavioural card:** every reachable state of the inputs, reads, previews and writes the blocks allow,
   with each law checked in each state. A failure MUST print the shortest sequence of edits, presses and answers that
   reaches it.
8. **Report a budget overrun** as an overrun. A search that stopped early MUST NOT pass.
9. **Tie the card to the code through tags.** Every tag in the card's code files that carries its surface word MUST be
   accounted for by the model. Every `was:` tag MUST exist in the code.
10. **Hold the pins.** The registry, the transitions table and the model MUST be the pinned bytes. A local edit MUST
    fail.
11. **Hold debts as ratchets.** A debt that has names MUST be keyed by name. A debt that has none MAY be a count. Each
    MUST only shrink. A name the record does not hold MUST fail, even when another was removed.
12. **Count dead ends** per card, and hold the count as a ratchet in both directions (L14).
13. **Hold the cases.** The list of cases MUST be what the cards generate, and a marker MUST name a declared case
    (Section 8.8).
14. **Never write** to the tree it reads.

### 10.4 Statuses

A checker answers every check with one of four statuses. There is no partial credit.

| status | meaning |
|---|---|
| `pass` | the check ran and the checks held |
| `fail` | the check ran and found a violation; it names the reasons |
| `unimplemented` | the check does not exist yet; it is not a pass |
| `error` | the check could not run |

A check that needs a node and has none MUST answer `unimplemented`, and MUST NOT answer `pass`. Section 9.9 maps these
to HSL.

### 10.5 Heuristic checks

A check that reads source text, rather than a model of it, is heuristic. It MUST say so in its answer and in its
summary. It MUST NOT be reported as a proof. A route derivation and a tag reader are examples.

A tag reader MUST count an expression in a tag position that it cannot read, per file, and that count MUST only fall.

### 10.6 Red paths

A check that has never gone red is an untested half. A conforming checker MUST ship a self-test that plants defects and
fails unless every one goes red. It MUST plant at least:

- one defect for each of L1 to L13;
- a `confirm:` that disagrees with CC's table, and a registry edited in place;
- an unknown key, an empty glob, and a block that parses to nothing;
- a stage advance with a missing row, and a model state the card leaves out;
- a closed gap that was not deleted, and a fixture smaller than the card on one layer;
- a dead end, a bare `terminal:`, a confirmed write that signs no row and can be undone, a write that signs no row and
  cannot be undone in one step, a `way_back` on a write that signs a row, and a `via: none` with no gap;
- a landing stop that can be undone in one step, a navigated stop with a confirm, a stop whose delay harms with a
  confirm, and a stop whose confirm asks for more than one step;
- a `step` write whose cost is not drawn, a `held` write sent before its outcome, and a hand-off that the chain does not
  cite back;
- an id in one of two joined files and not the other, and a bool that is neither `facet` nor `absent_route`;
- a re-read drawn as `loading`, a stale answer with no `freshness`, and a refusal that takes the entry of another id;
- a pill that draws one scope of the Commons as another, an addressed row left to one step, a `member:` that its family
  does not carry, and a `before:` that names no instance.

It MUST also plant cases that MUST stay green, such as a message at the surface's own scope, a decline, and a write in
flight with its Stop, each in one step. A checker that reads a second model of the same card SHOULD require the two to
agree on the number of states reached. CC is asked to publish shared known answers as `manifests/csd_vectors.json`.

### 10.7 Output

A failure line MUST name the card, the law or token, the instance or step, and where useful the shortest sequence. A
checker MUST print, with every answer, what it read.

## 11. What this standard does not establish

A card that passes says nothing about the matters below. A reader MUST NOT infer them.

1. **It is not a proof about code.** The model reads the card. The code is tied to it only through tags, which flows
   also drive. A screen whose code disagrees with its card in a way the tags do not show passes.
2. **Time,** and the order of two requests in flight, beyond "an answer for an older question is not drawn". No law
   says how often a screen asks again, or how old a held answer can grow.
3. **What a write's answer says** beyond done, refused or unanswered, the kinds of `answers:` and the listed
   `refusals:` aside.
4. **More than one element.** A `per:` instance is checked for one. That two do not interfere is carried by the key in
   the tag.
5. **Text content.** A text is blank or filled, and whether it equals what was asked.
6. **Layout, colour, wording, translation and accessibility.** Nothing here is a usability claim, a native review, or an
   accessibility claim. L15 orders two instances and says nothing else of layout.
7. **The node.** `where:` guards and the three branches are the card's reading of the server's source. A card says which
   were observed on a node.
8. **Whether a scope is right.** `confirm:` trusts the card's `scope:` and `entered_at:`. That a row lands in the same
   room as the surface, and not another room of the same circle, is the card's claim. Two circle names cannot say it.
   That a row's ScopePill draws the scope of the surface the row opens is the card's claim too. So is that a write which
   says `entered_at: item` carries nothing chosen or entered off its row, and that a write is no share and no forward.
9. **What a covering sheet hides.** L12 counts a Field as drawn while a sheet is open over it. A sheet that lists
   everything it sends under `shows:` does not lean on that.
10. **That the hash a preview shows is the hash that lands.** The node may stamp a new instant and id onto the values.
11. **Repeats, and a write that outlasts its answer.** The model follows one flight per write. A call join is not a
    write in flight.
12. **A confirm that depends on a served value.** `confirm:` is one boolean. A supersede is read by the cell's boolean,
    though the manifest reads its widening from `by_scope_change` (CC 4.4.3.14). CC 4.5.13 states "Keeping an answer
    alive is not a new choice, and widening it is." A replacement is therefore confirmed even where it keeps its scope.
    That over-confirms and never under-states.
13. **That the checks agree with the Constitution's kernel.** The two models are not composed (Section 6.1).
14. **Section 9.** No implementation checks it. A digest of a route list shows only that the file is the one named, not
    that it is complete or correct. A `served` route may still misbehave, and a stake's date is the register's word.
15. **A ruling's content.** `confirmed_at: {ruling: ...}` MUST NOT be blank. That the citation says what the card says
    is not checked. That a write declared `way_back: none` cannot be undone, that a control is `landing`, and that a
    delay `delay_harms`, are the author's claims.
16. **Confirmed by a step or a held answer, in a card explored in parts,** and that a passed local is final at a
    hand-off.
17. **A stop that declares no `reach`.** No verb of the transition table is a stop verb. A write that is a stop and says
    nothing is not known to be one, and it is not checked.
18. **A passing card is not a run.** A card says separately which claims were observed on a node and which were read
    from source. A flow that ran green once is one run on one edition.

A derivation from source text follows what it can resolve. It does not see state that reaches the screen by a path
outside the code it reads.

## 12. Security and privacy considerations

### 12.1 A screen discloses no more than the read answered

A screen MUST NOT draw a value that the node did not send for this question. L3, L4 and L11 are the checks: a default
drawn as the node's number, an old answer drawn beside a new key, or an answer drawn for a different subject discloses
what was not asked.

L5 holds the other side. An act that is not the reader's to know is absent. A disabled control reveals that the act
exists, so a card SHOULD use absence where existence is itself private.

### 12.2 Refusals and reason ids

A reason id discloses why the node declined. A card MUST draw only the reasons the node sent. It MUST NOT infer a
reason, and MUST NOT draw one for a read that failed.

### 12.3 The person's choices are the person's

The Constitution states who signs a person's queue.

> An agent signs no item of a person's queue: the person's choices are the person's. (CC 4.5.13)

A card for a surface that serves an agent MUST NOT give it an Action that issues a write on an item of a person's queue.

### 12.4 Combinations

A screen composed of several answers can show what no single answer shows, as HSL 3.6 notes of a set of records. A card
SHOULD list under Untested any combination of fields whose joint view discloses more than each alone.

### 12.5 Examples, fixtures and reports

Cards, flows, topologies and reports are shared artifacts. They MUST NOT hold credentials, tokens, private keys or
unredacted personal data. An `example:` SHOULD be redacted or invented. A report or screenshot of a real node, and
checker output that prints unreleased strings, MUST be treated as internal until reviewed.

### 12.6 Test hooks and fixtures

A client that exposes tags to an automation interface enlarges its attack surface, and SHOULD do so only in a test mode.
A topology fixture builds a mesh with keys that mean nothing. A passing flow on it says nothing about the identities,
custody or roots of a real deployment.

## References

### Normative

- BCP 14: RFC 2119 and RFC 8174.
- CIRISConstitution (CC): CC 4.5.13, CC 4.4.3.14, CC 3.4.14, CC 3.3.13, CC 3.1.7, CC 5.2, CC 2.6.1.4, CC 2.4.1.1 and
  CC 2.1.
- CC `manifests/ui_primitives.json`, `manifests/transitions.json`, `manifests/namespace_registry.json`,
  `manifests/family_model.json`, `manifests/signed_object_v2.cddl`, `manifests/topology_vocabulary.json`,
  `manifests/choice_item.cddl` and `manifests/view.cddl`.
- CC `formal/event_lifecycle` and `formal/screen`.
- For an Evidence card, and for Section 9 only: HSL, `draft-moore-ciris-hsl-00`, spec `ciris/hsl/0` (a draft, not
  frozen), and CC `manifests/refusal_tokens.tsv`.

### Informative

- CC `manifests/csd4_chain.json`: the chain from the formal models to topologies.
- CC `manifests/refusal_tokens.tsv`: the refusal tokens of the Constitution's doors.
- The server's topology document, and the route list it is asked to publish.
- One implementation exists. It is not the reference.
- Specification by Example, approval testing, spec-driven development, controlled vocabularies, and design by contract:
  prior art for a document that is also a test.
