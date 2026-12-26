# `formal/consent` — the consent plane, model-checked

**Why.** The consent plane has four state-table variables (`consent.state`, `consent.decay`,
`consent.community_trust`, `consent.replication`). This module realises all four and checks the
properties listed below, which state some of what CC 3.3.1, 3.3.7, 4.4.3.30, 2.4.1.1 and 2.6.7 say
about them. The fold is the per-party fold of CC 3.3.1 and CC 4.4.3.30: each party's rows are folded
apart, the party of a row is read at that row, and the joint reading blocks on any party's revocation.
The causal kernel runs the same fold, and its case table is checked here, case for case
(`Inv_KernelCases`). What the module leaves out is listed at the end.

A run here is a search of every state inside the bound below. It is not a proof beyond that bound.

**What it models.** One receiver, holding the rows it admitted in admission order (the index is the
row id). Two consent series:

- **`st`, `consent:state`.** The stance on a Contribution about an agent key `K`, whose one owner is
  the person `P`. `K` signs its own rows. `P` signs with the keys of its self roster: `a`, seated at
  roster head `V1` and evicted at `V2`, and `b`, seated at both. A row of `P`'s names the roster head
  it speaks at and the key it is for (`for_key_id`: `K`, or another key `J` that `P` owns). A grant
  carries a `scope` and optionally a `valid_until`; the substrate emits `expired` naming the lapsed
  grant. A party withdraws its own revocation. An `analyze:capacity` use (the Score action) happens
  only on the joint reading below.
- **`ct`, `consent:community_trust`.** The capture grant for one node's sealed traces. The node, or
  its owner at the head the grant names, grants; a node-authored grant lists that owner. The node, the
  agent key, or the owner at the head the revocation names, revokes. The agent key's own grant names
  no head and answers only the agent key's own revocation. The owner a node grant lists may withdraw
  that grant whatever ownership later becomes. A trace at instant `now` is captured only on the
  reading below.

**Who a party is (CC 4.4.3.30).** The party of a row is the one its signer speaks for at that row,
never at a later head. The roster keys of one self are one party, so `a` and `b` both speak for `P`.
A key in no self's roster (`K`, the node, the agent key) is its own party. A roster key that no
roster head the row names seats speaks for no party: `a` naming `V2`. Such a key's grant counts for no
one, and its revocation blocks until that same key grants again. An owner's row counts toward `K`
only where it names `K`. A `withdraws` is a revocation of the party whose row it withdraws.

**The fold, party by party (CC 3.3.1, CC 4.4.3.30).** A party's `R` is the latest `asserted_at` over
its revocations and the withdrawals of its rows; a withdrawn revocation still counts at its own
instant. A grant of the party counts only where its `asserted_at` is after `R` and every such row is in
its causal past. Among the counting grants, one with another in its causal past replaces it, and
concurrent grants both count, their scopes uniting. Only the party's own later grant answers its
revocation. A row's causal past is a prefix of the receiver's held rows: a grant names rows `1..k`.

**The joint reading.** For `consent:state` on `K`: granted where at least one of `K`'s parties (`K`,
`P`) has a counting grant covering the need and no party is revoked, a key that speaks for no party
included; an expired party neither grants nor blocks. For `community_trust`: capture runs on a
counting grant of the node or an owner while no party that grant binds is revoked. A grant at head
`h` binds the node, the agent key and the owner at `h`, and it is stopped by the owner at any later
held head too, since that owner owns the node.

**Scope.** A token covers a need where it equals the need or is a segment prefix of it. The capacity
need is `analyze:capacity`: a bare `analyze` grant covers it, `analyze:train` does not, and
`analyze:capacity` does not cover a bare `analyze` need. A grant naming no token matches nothing.

**Standing and window, kept apart (CC 2.4.1.1).** A `ct` row's standing is read at the owner-binding
it names: the signer is the owner there, or the node listing that owner. It does not read
`asserted_at`, the clock, or the newest binding the receiver holds. The window (`R`) is read from
`asserted_at`.

**Admission freshness (CC 2.6.7).** A row whose `asserted_at` precedes the receiver's clock by more
than `W`, when the receiver first holds it, is refused (`asserted_at_stale`) and moves nothing.

**A handover.** The node's owner-binding `B1` (owner `o1`) is held from the start. From receiver clock
`TX` the receiver may hold `B1`'s withdrawal, and then `B2` (owner `o2`); between the two the node has
no owner. `B2` has the withdrawal in its causal past and never arrives first. A row naming `B2` waits
until `B2` is held, and its age is judged when the receiver first holds it. `o1` may still sign at head
`B1` (CC 2.4.1.1 "the limit").

**What the withdrawn owner keeps.** CC 3.3.1: "a new owner's revocation door is this fold's and no
other — its own grant or revocation, read as its own voice, never the old owner's seat", and "A new
owner does not inherit the old owner's revocation seat — it asks the node to re-grant, or emits its
own grant, which is its own consent and restores no other party's." So `o1`'s revocation, made while
it was the owner, is `o1`'s own party's. It stops the grants at `B1`, which bind `o1`, and never a
grant at `B2`: the new owner's own grant, or the node's re-grant at `B2`, carries capture while
`o1`'s revocation stands unanswered (`Wit_NewOwnerPastOldRevocation`,
`Inv_WithdrawnOwnerNeverStopsNewOwner`). The new owner's grant does not answer `o1`'s revocation
either, so under `counts` a node grant at `B1` stays stopped (`Wit_WithdrawnOwnerStopsOldGrant`).
One lever stays with `o1` by CC 3.3.1's "whatever ownership later becomes": as the key a node grant at
`B1` lists, it may withdraw that grant after the handover. The withdrawal is the node's revocation,
and the node binds every grant, so capture stops on the new owner's grant too until the node grants
again naming it (`Wit_ListedKeyStopsNewOwner`). It is one withdrawal per node grant that lists `o1`.

**The adversary.** It signs as a stranger. It signs as `o1` after `TX`, at head `B1` or naming `B2`,
with any `asserted_at`. It signs as `a` naming `V2`. It signs `P`'s grant for another key. It backdates
any party's row within and beyond `W`. It forges `expired` under a non-substrate key. It grants
replication as a stranger. A replayed admitted row deduplicates on its id; a replayed refused row
reaches the verdict it reached before.

**Decay and replication.** The agent's consent module walks `identity_severed`,
`patterns_anonymized`, `complete`, once the `consent:state` reading is revoked or expired, under weak
fairness. `consent:replication` (CC 3.3.7) is a directed grant, one peer per grant, by the node or its
owner; the node ships captured traces to a peer only while a grant naming that peer is live.

**A row that waits.** CC 2.6.7 checks a row's age "at the node that first receives it". A row that
waited on `B2` is counted with the `asserted_at` it carries, however long it waited. So `W` bounds
how far a row is dated before the receiver first holds it, not before it is counted, and a revocation
that waited covers captures decided while it waited, further back than `W`
(`Wit_WaitedRevocationReachesPastW`; `Inv_CountedWithinW` and `Inv_LateRevocationWithinW_Waited` are
both violated). No capture is unmade by it: a boundary excludes grants, never traces already
captured (CC 3.3.1).

## A tension in the text, reported and not resolved

Two sentences say what the end of an owner-binding does to a capture grant that counted under it.

- CC 3.3.1: "So a later ownership transfer neither admits nor un-admits a grant already made, and
  every peer reaches the same verdict once the binding rows have replicated."
- CC 3.1.2.1: "Once a reader holds the binding that replaced an act's own, that act is in force for
  nobody unless it was receipted." CC 2.4.1.1 says the same of every standing: an act at an older
  head "counts there and is never in force after the end".

Both agree on the **verdict**: the grant counted at `B1`, and nothing later changes that
(`Prop_TransferMovesNoVerdict`, `Inv_SameVerdictOnceHeld`). They part on whether the grant still
**authorises capture** at a receiver that holds `B1`'s end. The constant `InForce` carries each
reading, and neither is chosen here.

| | `InForce = "counts"` (CC 3.3.1 read alone) | `InForce = "ends"` (CC 3.1.2.1, CC 2.4.1.1) |
|---|---|---|
| A grant at `B1`, after the receiver holds `B1`'s end | stays in force | is out of force |
| A capture decided holding `B1`'s end | may rest on a `B1` grant | rests only on a `B2` grant |
| The capture reading at each step of the handover | unchanged | goes from `granted` to `none` where only `B1` grants carried it |
| `o1`'s grant at `B1` after `TX` | is admitted and capture runs on it at every receiver, stopped by `o2`'s revocation | runs only at a receiver that does not yet hold `B1`'s end |
| `Prop_TransferKeepsFold` | holds | **violated** (`Consent_ends_vs_331.cfg`) |
| `Inv_ReplacedBindingEndsGrant` | **violated** (`Consent_counts_vs_3121.cfg`) | holds |

## State-table realisation

| STATE_TABLE variable | Model expression | Values |
|---|---|---|
| `consent.state` | `StNow` | `none`, `granted`, `revoked`, `expired` |
| `consent.decay` | `decay` | `none`, `identity_severed`, `patterns_anonymized`, `complete` |
| `consent.community_trust` | `CtNow.v` | `none` is `absent`, `granted`, `revoked` is `bounded` |
| `consent.replication` | `p \in ReplPeers` per peer | `none`, `granted` |

## The bound, and what ran

Constants are the same in every configuration: instants `0..4`, `W = 1`, `TX = 2`, `valid_until` two
instants after the grant, at most three admitted rows (none in `Consent_cases.cfg` and the `_form`
configurations, which read no row), one node, one agent key `K`, one owner person with two roster
keys and two roster heads, two owner-bindings. A grant's causal past is all held rows or none; `P`'s
grants by `b` name all held rows, and `a` grants only naming `V2`, to lift its own block.
`Consent_replication.cfg` runs two peers over two admitted rows. `Consent_ruled_st.cfg` and the two
liveness plants on `consent:state` run over two admitted rows; `Consent_st_three.cfg` is the
three-row base of the one witness that needs a third row. TLA+ tools 1.7.4.

`ConsentCases.tla` is written by `cases_from_kernel.py` from the kernel's consent fixture
(`crates/ciris-kernel/tests/fixtures/consent_state.json`): 31 cases of one party's fold, 13 of the
joint reading, 19 of the consent read and 10 of the scope rule. `Inv_KernelCases` folds each with the
model's own `FoldOf` and `Read`, and three more scope cases of the model's own (`analyzed` among them).

`bash formal/consent/check.sh` runs every configuration, plant and witness and exits 0 when each gives
the verdict it must. `runs.tsv` records what has run. The whole file has run once to the end, on 2026-12-24, and every
line gave the verdict it must: six closing configurations, 46 planted breaks and 38 witnesses, in 60
minutes 41 seconds on a shared machine. A search of `consent:state` over three admitted rows, with a
wider row choice than the present one, did not finish: it had reached 12,127,268 distinct states with
3,603,428 left on its queue. The present bound for `Consent_ruled_st.cfg` (two rows) is set from that.

| Config | Mode, plane, `InForce` | Reading | Must give | Result |
|---|---|---|---|---|
| `Consent_cases.cfg` | `ruled`, no rows | the kernel's case table under the model's fold | closes | **closes**, 5 distinct states |
| `Consent_head_form.cfg` | `ruled`, `ct`, no rows | the three checks of form over all 450 `ct` rows | closes | **closes**, 13 distinct states |
| `Consent_ruled_st.cfg` | `ruled`, `st`, two rows | the per-party fold on `consent:state`; scope, expiry, decay; three temporal properties | closes | **closes**, 96,881 distinct states |
| `Consent_replication.cfg` | `ruled`, `ct`, two peers, two rows | the replication grant and the send | closes | **closes**, 6,378,216 distinct states |
| `Consent_head_counts.cfg` | `ruled`, `ct`, `counts` | the per-party capture reading, standing at the named head | closes | **closes**, 34,354,666 distinct states |
| `Consent_head_ends.cfg` | `ruled`, `ct`, `ends` | the same, a grant at `B1` out once `B1`'s end is held | closes | **closes**, 14,022,697 distinct states |
| `Consent_counts_vs_3121.cfg`, `Consent_ends_vs_331.cfg` | `ruled`, `ct` | each reading of the tension against the other's sentence | `Inv_ReplacedBindingEndsGrant`, `Prop_TransferKeepsFold` violated | **violated** |
| `Consent_waited_counted.cfg`, `Consent_waited_reach.cfg` | `ruled`, `ct` | the ruled reading against a bound it does not give | `Inv_CountedWithinW`, `Inv_LateRevocationWithinW_Waited` violated | **violated** |
| 28 plant configurations (30 runs) and 12 plant runs against the case table | see the property table | each planted break | its named property violated | **each violated** |
| 38 witness runs | see below | each scenario | reached | **each reached** |

**Witnesses.** Each scenario below is the negation of a `Wit_*` predicate in the module, and
`check.sh` requires TLC to reach it, so that a closing run is not vacuous.

- Under `counts`: after `TX`, `o1` signs a grant at `B1` and a capture rests on it
  (`Wit_OldHeadAfterTransfer`); a grant at `B1` is admitted by a receiver holding `B2`; a capture is
  decided holding `B2`; `o2` grants at `B2`; the node grants at `B2` and at `B1`; `o1` revokes at a
  receiver holding `B2`; a grant backdated within `W` is admitted; a revocation is admitted after a
  capture whose instant it covers; a capture rests on a party's own later grant naming that party's
  revocation (`Wit_FreshGrantAfterRevocation`); the agent key and `o2` revoke; a row that waited is
  counted, and a capture rests on a grant counted more than `W` after its `asserted_at`; a revocation
  that waited reaches past `W`; a capture holding `B2` rests on a grant `o1` signed at `B1` while the
  receiver held `B2`; `o2`'s grant carries capture while `o1`'s revocation stands
  (`Wit_NewOwnerPastOldRevocation`); `o1`'s revocation stops the node's grant at `B1` at a receiver
  holding `B2` (`Wit_WithdrawnOwnerStopsOldGrant`); `o1`, as the listed key, withdraws the node's
  grant after the handover and capture stops on `o2`'s grant (`Wit_ListedKeyStopsNewOwner`); the
  agent key's own later grant lifts its own block (`Wit_AgentLiftsOwnBlock`).
- Under `Consent_replication.cfg`: a peer holds captured traces (`Wit_PeerHolds`).
- Under `ends`: `o1`'s grant at `B1` after `TX` carries a capture at a receiver without `B1`'s end; a
  capture is decided holding `B2`; the capture reading goes to `none` once the receiver holds `B1`'s
  end (`Wit_FoldEndsOnArrival`); the node grants at `B2`; `o1` revokes holding `B2`; a capture rests on
  a grant that waited; `o2`'s grant carries capture past `o1`'s revocation; the listed key's
  withdrawal stops `o2`'s grant.
- On `consent:state`: the substrate emits `expired`; decay reaches `complete`, and starts on expiry;
  a use follows a revocation, on a fresh grant; a use rests on two concurrent grants of one party
  (`Wit_ScoreOnConcurrentGrants`); `P` revokes with `a` and answers with `b`, and a use rests on `b`'s
  grant (`Wit_PersonAnswersWithOtherKey`); after `a`'s eviction, its revocation at `V1` still blocks
  `K`'s own grant (`Wit_EvictedKeyRevocationBlocks`); `a`, naming `V2`, revokes and then lifts its
  block by its own grant, and a use follows (`Wit_UnresolvedKeyLifts`); a withdrawn revocation still
  blocks (`Wit_WithdrawnRevocationStillBlocks`).

## INVARIANTS

| Property | Statement | CC | Planted break |
|---|---|---|---|
| `Inv_KernelCases` | Every case of the kernel's consent table gives the kernel's answer under the model's fold. | 3.3.1, 4.4.3.30 | twelve plants of the fold, each run against the table |
| `Inv_RevocationIsBoundary` | A use rests on some grant; that grant is after every revocation of its own party and has each in its causal past; every party that could block the use has no revocation left unanswered by its own later grant naming it. Stated on the held rows, without the fold. | 3.3.1, 4.4.3.30 | `no_boundary`, `one_boundary`, `party_head`, `withdrawn_dropped`, `unresolved_revoke_ignored`, `unnamed_regrant` |
| `Inv_RevokedOverridesGranted` | No use rests on a grant dated at the instant of a held revocation of its own party. | 3.3.1 | `no_boundary`, run with this property alone |
| `Inv_EvidenceIsAParty` | Every grant a use rests on is `K`'s, or `P`'s by a key seated at the roster head it names and for `K`; on `community_trust`, the node's or an owner's. | 4.4.3.30 | `unresolved_grant_counts`, `owner_any_key` |
| `Inv_PersonCanRegrant` | Whenever no party but `P` holds an unanswered revocation, `P`'s later grant by any seated key, naming every held row, grants. | 4.4.3.30 | `party_signer` |
| `Inv_StrangerNeverGrants` | No held row is a stranger's; a held capture grant is the agent key's (no head), or names a binding and is that binding's owner's or the node's listing that owner; a held withdrawal is the listed key's; a held `consent:state` row is `K`'s, `a`'s or `b`'s. | 3.3.1, 2.4.1.1 | `instant`, `stranger_ok` |
| `Inv_HeldUntilBindingArrives` | No row that names `B2` was counted by a receiver that did not hold `B2`. | 3.3.1 | `no_wait` |
| `Inv_BackdatedGrantRefused` | No held grant is `o1`'s and names `B2`, whatever instant it writes. | 2.4.1.1, 3.3.1 | `instant` |
| `Inv_InstantBuysNoStanding` | Two `ct` rows that differ in `asserted_at` alone reach one verdict, over all 450 rows the adversary can write. | 2.4.1.1 | `instant` |
| `Inv_SameVerdictOnceHeld` | A receiver without `B2` either waits on a row or reaches the verdict a receiver holding `B2` reaches. | 3.3.1 | `current_view` |
| `Prop_TransferMovesNoVerdict` | At each step of the handover no row that had a verdict gets another. | 3.3.1 | `current_view` |
| `Prop_TransferKeepsFold` | At each step of the handover the capture reading is what it was. Holds under `counts` only. | 3.3.1 | `InForce = "ends"` |
| `Inv_ReplacedBindingEndsGrant` | No capture decided holding `B1`'s end rests on a grant at `B1`. Holds under `ends` only. | 3.1.2.1, 2.4.1.1 | `InForce = "counts"` |
| `Inv_OwnerCanRecant` | While capture runs, the node, the agent key and the owner at every held binding can each revoke now, and the node's, the agent key's or the newest owner's later revocation stops capture; while `K`'s stance is granted, `K` and `P` can each revoke and either stops it. | 3.3.1 | `literal_signer` |
| `Inv_WithdrawnOwnerNeverStopsNewOwner` | At a receiver holding `B2`, `o1`'s revocations decide no grant at `B2`. | 3.3.1 | `former_owner_blocks` |
| `Inv_BackdateBounded` | No held row was first held more than `W` after its `asserted_at`. | 2.6.7 | `no_W` |
| `Inv_CountedWithinW` | No held row was counted more than `W` after its `asserted_at`. **Violated** by a row that waited on `B2`. | none: the text gives no such bound | (`Consent_waited_counted.cfg`) |
| `Inv_LateRevocationWithinW` | A revocation that did not wait, admitted after a use, reaches back to it only within `W` of its `asserted_at`. | 2.6.7 | `no_W`, run with this property alone |
| `Inv_LateRevocationWithinW_Waited` | The same of every revocation. **Violated** by a revocation that waited on `B2`. | none: the text gives no such bound | (`Consent_waited_reach.cfg`) |
| `Inv_ReplacedGrantSilent` | No use rests on a grant that a later counting grant of its party has in its causal past. | 3.3.1, 3.5.1 | `replaced_counts` |
| `Inv_EmptyScopeMatchesNothing` | Every `analyze:capacity` use rests only on grants whose scope covers `analyze:capacity` by segment. | 3.3.1, 3.4.5 | `any_scope` |
| `Inv_DecayForwardOnly` | Decay starts only when the `consent:state` reading is revoked or expired. | 3.3.1 | `eager_decay` |
| `Prop_DecayForwardOnly` | Decay never steps backward. | 3.3.1 | `decay_back` |
| `Prop_DecayCompletes` | Once started, decay reaches `complete`. | 3.3.1 | `decay_stalls` |
| `Prop_DecayStarts` | If the reading is revoked or expired from some point on, decay starts. | 3.3.1 | `decay_never` |
| `Inv_ExpiryEmittedBySubstrate` | Every held `expired` row is the substrate's and names a held grant whose `valid_until` it does not precede. | 3.3.1 | `forged_expiry` |
| `Inv_ReplicationNeedsDirectedGrant` | The node never sends to a peer without a live replication grant naming it. | 3.3.7 | `blind_send` |
| `Inv_ReplicationGrantHasStanding` | No live replication grant is a stranger's. | 3.3.7 | `stranger_repl` |

Every property is paired with a planted break that `check.sh` runs and that must violate it. `TypeOK`
has none. `scope_equality` and `scope_bare_prefix` (`analyze` covering `analyzer` or `analyzed`) are
caught by the case table only: the behaviour has one need. `Prop_TransferMovesNoVerdict` and
`Inv_SameVerdictOnceHeld` compare the same two verdicts, and one plant breaks both.
`Inv_BackdatedGrantRefused` is implied by `Inv_StrangerNeverGrants`.

## What is assumed and not checked

- **One receiver's view.** Two owner-bindings and no third; two roster heads, both held from the
  start of their instants; the binding rows' own admission and a fork between two replacements are
  not modelled.
- **A causal past is all held rows or none** in the behaviour; the case table carries the other
  shapes (a grant naming only the earlier of two revocations).
- **Receipts are not modelled.** Under `ends` no grant at a replaced binding is kept in force by a
  clean receipt (CC 2.7.5).
- **Withdrawals.** On `consent:state` a party withdraws its own revocation; on `community_trust` the
  listed owner withdraws a node grant. Other withdrawals (a grant withdrawn by another named party)
  are not generated.
- **The owner's device key at an instant.** CC 3.3.1 reads the attester of an owner-authored capture
  grant as "a live roster key of the owner's fedID at the grant's `asserted_at`"; on `community_trust`
  each owner has one key and no roster, so that sentence is not checked.
- **Persons as subjects.** The subject of `consent:state` is an agent key; a person's `delegates_to`
  proxies are not modelled. Delegation chains (CC 2.4.1.1 rules 3 and 4) are not modelled.
- **The consent-before-scoring admission gate** on `capacity:*` rows (CC 3.4.5) is not modelled; the
  Score action reads the same consent reading the gate reads.
- **The deletion window** and its breach signal (CC 3.3.1 D1–D4) are not modelled.
- **Several subjects, several nodes, and more than three rows** are not modelled.
- **Replication is a sender's discipline.** A replication grant is no row here and names no head.

Run: `bash formal/consent/check.sh` (with `TLA_JAR` naming `tla2tools.jar`). `--quick` leaves out the
two large closing runs.
