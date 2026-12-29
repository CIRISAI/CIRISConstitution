# `formal/trust_root`: the CC 3.2 T8 standing verdict, model-checked

**What this is.** A TLA+ model of the standing verdict `V(rows, t)` that CC 3.2 T8 states as a
normative state machine: `Rooted`, `Stalled` or `NotRooted`, over the rows a node holds and a
signer-stamped instant. It carries the T8 invariants as properties TLC checks, a planted fault for
each that the named invariant must catch, and a witness for each corner the invariants speak of. It
is the evidence for the register row `CLM-standing-verdict`.

**What it models.** One evaluating node and one root. The root is the lineage of a genesis bundle
(T5). Its head is the bundle in force, and a later bundle naming `prev` moves it (T6). There is no
separate head object and nothing cosigns one.

| Input (T8) | In the model |
|---|---|
| The lineage's heads | `held`: the genesis `g` (version 1), `a2` (version 2, on `g`), with `Fork` a second bundle `b2` at version 2 on `g`, and with `Deep` a third version `a3` on `a2`. A later bundle is an amend carrying the statements of some holders (`sig`), counted at read time, or one holder's recovery (`rec`). A bundle's own instant is its version less one |
| The Receipts held for each | `rN`: how many distinct services' Receipts for a bundle count, up to the quorum; `rAt`: the issue instant of the newest. Of `NServices` services, all but `Faulty` register one bundle for each version, so two bundles at one version both reach the quorum only through a faulty service |
| The bundle in force: `holders`, `charter` | `Holders`, the same in every bundle; `Named`: the genesis charter names the services, or names none. The fork bundle `b2` always names services of its own, and those have always issued their Receipts for it. `cur` is the set of bundles in force for this node: the tips of its line |
| `revoked_after` bounds | `krev`: of each holder's genesis key; `orev`: of the key that signed the acceptance edge. Bounds only lower. A bound on a holder's key takes the holder out of the live holders and voids its statements over a later bundle; it never unmakes the first bundle. `unb`: the holders whose genesis key its own row revoked with no bound; `fx`: the holders whose genesis key a row signed by another key revoked, which moves nothing. With `Uncountable`, a service's key is revoked below a Receipt it issued and that Receipt falls out of the count (`Uncount`) |
| The acceptance edge and the head it names | `edge`: none, present, withdrawn, recanted or tombstoned; `edgeHead`, the node's one acknowledgement; `edgeAt`, the edge's own signed instant, within `Skew` of the clock at admission |
| *t* | every instant: `VAt(t)` is checked for all `t` in `0..MaxT`. `clock` is the evaluating clock, which `VAt` never reads |
| Each seat's `identity_type`, the halt latch, an `infrastructure` room's founder margin, and the Receipts once the edge is written | arguments, not state the verdict reads: an invariant quantifies over the values of each (i, v, T7, T6) |

`Rooted` needs a live edge, a bundle in force, and a strict majority of the holders live. A holder
is live at `t` while a key that a bundle in force seats for it has no revocation in effect: `t` is
before its genesis key's bound, or a bundle in force descends from its recovery. `Stalled` is the
same with fewer live holders. Everything else is `NotRooted`.

The attach-time clauses guard one action, `Attach`, and nothing else reads them: the head is
receipted by a quorum of the services its predecessor's charter names, and its newest Receipt is
within `AttachWindow` before the edge's own instant. Where no services are named the edge names a
head the consumer holds out of band (`Anchors`): the genesis alone, and in one configuration the
second or the third version as well (T4a, T5).

**Which bundles are in force.** After the edge is written the node follows the lineage with no
Receipt and no further acknowledgement. A bundle stands for the node where it and every bundle it is
built on count there, read in the order T6 gives:

1. *The count* (CC 2.6.1.11), read at read time against every `revoked_after` bound.
2. *Self-forking.* The fork `b2` is void for every reader where each of its voices also voiced the
   third version, and more of the live holders at the genesis voiced only that line than only the
   fork. A tie voids nothing.
3. *The node's line.* A bundle behind the head the edge names is void for the node. The one such
   pair here is the fork behind the third version. `a2` and `b2` name the same bundle, so neither is
   behind the other and both are tips.
4. *One say.* A holder whose recovery `a2` stands beside the fork, with its own statement counting
   in the fork, has no say at the genesis. The recovery does not count for the node, and the fork is
   counted on the statements that remain.

The bundles in force are the tips of what stands. A head that no longer stands is read as its
nearest ancestor that does. The first bundle always stands: the node holds it with every holder's
statement made, and no bound unmakes its count (CC 2.6.1.11).

**What it checks.** Five configurations close on every row below: `TrustRootVerdict.cfg` (services
named, two versions with the fork and one faulty service), `TrustRootVerdict_revoked.cfg` (a Receipt
may fall out of the count), `TrustRootVerdict_deep.cfg` (a third version, no fork),
`TrustRootVerdict_anchored.cfg` (no services named, three versions with the fork, the genesis held
out of band) and `TrustRootVerdict_lined.cfg` (the same, where the consumer may hold the second or
the third version out of band, so the fork is beside or behind the node's line).

| Property | The sentence of the text it checks |
|---|---|
| `Inv_i` | (i) "A seat whose `identity_type` at seating includes `node` never moves a state by its own signature." Whatever bundles such a seat has signed, the count of every bundle is the same, and the count is the one place a statement is read. The bundles in force are compared where such a seat has signed every bundle and where it has signed none |
| `Inv_ii`, `Prop_ii` | (ii) "V(rows, *t*) is constant on every interval of *t* that contains no `effective_at` and no `revoked_after` of any row — a lapsed timer (drill staleness, an expired `attach_window_secs`, a missed `receipt_cadence_secs`) never moves `Rooted` or `Stalled` to `NotRooted`." `Inv_ii`: `VAt(t) = VAt(t+1)` unless a bound sits at `t+1`, and V is the same whatever the clock reads. `Prop_ii`: a step that moves only the clock moves no verdict |
| `Inv_iii` | (iii) "A key revocation reaches behind only through its `revoked_after` bound, per (viii)." A bundle whose statements were each made before their signer's bound keeps its count |
| `Prop_iv` | (iv) "The edge-written transition is enabled only on a head whose counted Receipts are fresh and at least `receipt_quorum`, or, where the charter it is judged under names no services, on the head held out of band (T4a, T5). A stale or under-quorum head never yields `Rooted` on attach." Freshness is read against the edge's own instant; with no services named the edge names a head held out of band |
| `Inv_v` | (v) "A `constitutional` halt moves no state here: *V* at *t* is the same with and without a latched halt, whatever roster rows land between." |
| `Inv_vi`, `Prop_vi` | (vi) "Deleting the acceptance edge is sufficient for `NotRooted` from any state, and from `NotRooted` *for want of an edge* nothing but a new edge naming a head re-enters `Rooted`." The deletion is enabled in every state with an edge |
| `Inv_vii` | (vii) "V(rows, *t*) is independent of the order in which the rows arrived — the fold commutes — so it is byte-equal on every node holding the same rows. It holds with no exception: a fork of a root's lineage is folded and never frozen (T6)." The bundles in force the node reached row by row equal a fold over the rows it holds, in every state |
| `Inv_viii` | (viii) "A `revoked_after` lowered below a head's `asserted_at` is applied at read time, fail-closed … V(rows ∪ {*v*}, *t*) then equals V over the rows with *h* and every head descending from *h* removed, for all *t*. An attached node reads the bundle in force over the bundles that still verify (T6) … The signer leaves the live holders from the bound onward." |
| `Inv_FirstBundleStands` | CC 2.6.1.11: "A bound on a holder's key never unmakes the first bundle: its count stands once every holder it lists has made a valid statement over it." Whatever bounds are held, a node with a live edge stands on a bundle of the lineage and is `Rooted` or `Stalled` at every *t*, never `NotRooted` |
| `Inv_T7` | T7, *Scope*: "It is no leg of any root's standing, and T8 never reads it." V is the same whatever the founder margin of an `infrastructure` room is |
| `Inv_T4`, `Prop_T4` | T8, `NotRooted`: "Each attach-time clause is never a leg of V for a node already attached (T4)." A step that changes only the clock and the Receipts never moves `Rooted` or `Stalled` to `NotRooted` |
| `Inv_Stalled` | T8, `Stalled`: "every leg of `Rooted` holds except the holders' margin: fewer of the holders in force are live than a strict majority." |
| `Inv_RecoverEnabled` | T8, *Transitions*: "a holder's recovery, a later bundle under its recovery key, that restores the majority (`Stalled → Rooted`)" |
| `Inv_EndNoInstant` | T8: "The end of a standing enters V by the head its row names, never by an instant." Once the edge is ended V is `NotRooted` at every *t*, the instants before the end among them |
| `Inv_PredecessorSet`, `Prop_PredecessorSet` | T6: "A Receipt for a head is verified against the `transparency_services` of that head's **predecessor** … A later head is never verified against its own charter, which a fork head chooses." A head is receipted only on a quorum of the predecessor's set, and the edge is written on no other |
| `Inv_InForceByCount` | T6: "A later bundle is in force at an attached node once the node holds it with its predecessor, it is counted, and it is not behind that reader's line … No acceptance names each bundle, and no Receipt is needed, since Receipts gate attaching alone (T4a)." Every bundle that stands for the node is a bundle in force or in the past of one |
| `Inv_ReceiptsMoveNoHead` | T6: "The hard case is a record, and it moves no head" and "a Receipt gates attaching (T4a) and picks no tip". The bundles in force are those a step with no Receipts at all gives |
| `Inv_AckClosesBehind` | T6: "Holders revoked at head five can sign forks off head four forever, and none of them moves a reader that acknowledged head five". A bundle behind the head the edge names is never in force |
| `Inv_SelfForkVoid` | CC 2.7.8: "A self-forked change is void for every reader where, of the members seated at its heads, more voiced only the other line than only its own." T6: "A holder has left it only by a counted statement in a bundle it is behind." |
| `Inv_OneSay` | T6: "So where a holder's own statement counts in another successor that keeps that key, its recovery beside it does not count, and the other successor is counted on the statements that remain." |
| `Inv_NoServicesNoReceipt` | T6: "A charter that carries none of them **names no services**, and no Receipt counts." |
| `Inv_R1_LiveBase` | CC 2.6.1.11: "A later bundle counts when a strict majority of its predecessor's live holders have valid statements over it" and "A holder's key revoked with no bound takes that holder out of the live holders." Five seats, three revoked by their own rows with no bound: the two that stand conclude. One so revoked: two voices of four do not |
| `Inv_R2_OwnRow` | CC 2.6.1.11: "For a count over live holders, a holder's key is revoked only by that key's own row. A revocation of it signed by any other key takes nobody out of the live holders and sets no bound." Five seats, three revoked by another key: two voices are two of five and conclude nothing |
| `Inv_R3_Floor` | CC 2.6.1.11: "It also meets **the floor**: at least two such statements, or one where the predecessor lists one holder, whether or not the keys of the holders it lists stand." Three seats with two self-revoked, and a genesis of two seats with one self-revoked, conclude nothing on one voice; a predecessor seating one holder passes on its one voice |
| `Inv_WornDown` | CC 2.6.1.11: "So a lineage worn down to one holder whose key stands, of several listed, concludes no later bundle but a holder's recovery." In every reachable state, a later bundle that is not a recovery, over a predecessor with at most one live holder of several, is not counted |

**The planted faults.** `Plant` names one deliberately wrong reading. Each configuration below sets
one and must fail the property beside it; `run.sh` refuses any other outcome.

| Configuration `TrustRootVerdict_plant_…` | The wrong reading | Caught by |
|---|---|---|
| `seat_counts` | a node-bearing seat's statement over a bundle is counted with the holders' | `Inv_i` |
| `aging_detaches` | an attached node is `NotRooted` once its head's Receipts are older than the window on its own clock | `Prop_T4` |
| `revocation_reaches_behind` | a key revocation unmakes every statement of the key, whatever its bound | `Inv_iii` |
| `fresh_by_clock` | freshness is read against the evaluating clock, not the edge's own signed instant | `Prop_iv` |
| `attach_under_quorum` | the edge is written on a head with fewer counted Receipts than `receipt_quorum` | `Prop_iv` |
| `halt_folds` | a latched `constitutional` halt is a leg of the verdict | `Inv_v` |
| `end_by_instant` | the end of the edge is read by its instant, so V stays `Rooted` at instants before it | `Inv_EndNoInstant` |
| `first_seen_wins` | of two counted bundles on one predecessor the first seen is in force and the other is not | `Inv_vii` |
| `equivocation_freezes` | while two receipted heads at one version are held, the node adopts no bundle, so two nodes with the same rows stand on different bundles | `Inv_vii` |
| `unmade_head_stays` | a head whose count a lowered `revoked_after` unmade stays a bundle in force | `Inv_viii` |
| `bound_unmakes_first` | a bound on a holder's key unmakes the first bundle, so one holder's key revoked with no bound leaves no bundle of the lineage verifying and the node `NotRooted` | `Inv_FirstBundleStands` |
| `founder_margin` | `Stalled` is fed by the founder margin of an `infrastructure` room | `Inv_T7` |
| `own_charter` | a head's Receipts are verified against the services its own charter names | `Prop_PredecessorSet` |
| `later_needs_receipt` | a later bundle is in force only once it holds a receipt quorum | `Inv_InForceByCount` |
| `receipt_picks_tip` | of two tips, the receipted one alone is in force | `Inv_ReceiptsMoveNoHead` |
| `behind_line_moves` | a fork behind the head the edge names is a tip for that node | `Inv_AckClosesBehind` |
| `self_fork_stands` | a fork that its own voices left, and more of the live holders with them, stays in force | `Inv_SelfForkVoid` |
| `tie_voids` | a self-forked bundle is void at a tie | `Inv_InForceByCount` |
| `double_signer_counts` | a holder that voiced the fork and recovered beside it keeps its say, and its recovery is in force | `Inv_OneSay` |
| `unnamed_receipts_count` | Receipts count although the charter names no services | `Inv_NoServicesNoReceipt` |
| `revoked_in_base` | a holder whose key its own row revoked with no bound stays in the base of a later bundle's count | `Inv_R1_LiveBase` |
| `foreign_shrinks_base` | a revocation of a holder's key signed by another key takes that holder out of the base | `Inv_R2_OwnRow` |
| `one_voice_concludes` | the floor is dropped, so one voice of several seats concludes a later bundle | `Inv_WornDown` |

**The witnesses.** `TrustRootWitness.tla` states the negation of each corner the invariants speak
of, and `run.sh` requires TLC to reach every one. They are: `Rooted`; `Stalled`; `Stalled` at the
edge's own instant; `Rooted` again by a recovery; a later bundle in force, and one in force with
fewer Receipts than the quorum; a fall back to an ancestor; an edge whose signer is revoked; two
receipted heads at one version, both in force; a fork attempt beside a receipted head, both in
force; a holder live at two tips by its recovery on one; an attached node still `Rooted` on stale
Receipts and on a head that lost its quorum; two tips where no services are named; Receipts held and
not counted; the third version in force; the fork held and void behind the node's line; the fork a
tip beside a later bundle; the fork a tip again once the third version's count is unmade; a recovery
in force because the node's line holds the fork void; a self-forked fork void, and one at a tie in
force; a recovery with no say beside a fork that stands, and beside one that falls with it; a
recovery in force once a bound voids its holder's statement in the fork; a later bundle held on a
lineage worn down to one holder whose key stands; a bundle counted with the statement of a holder
whose key another key revoked; and a recovery by a holder whose key its own row revoked with no
bound.

## Readings

Places where the text of CC 3.2 admits two readings. The model takes the reading named first. The
text is unchanged.

1. **The edge's signer.** T8, `NotRooted`: "the edge's signer past its effective `revoked_after`".
   CC 2.4.1.1: "a claim signed by K is valid iff its `asserted_at` precedes `K.revoked_after`". The
   model reads the second: the edge counts iff its own instant precedes the bound, at every *t*. The
   other reading makes V `NotRooted` from the bound onward and `Rooted` before it.
2. **The instants V reads.** T8: "The only instants V reads are a key revocation's `revoked_after`
   bound and a row's own stated end." (ii): "constant on every interval of *t* that contains no
   `effective_at` and no `revoked_after` of any row". No row among T8's inputs is given a stated
   end, and `effective_at` is an instant the first sentence excludes. The model reads `revoked_after`
   bounds only.
3. **Whose charter names the services at attach.** T4a: "Receipts for it from `receipt_quorum`
   distinct services of the set T6 verifies it against." T6: "A later head is never verified against its own
   charter, which a fork head chooses." The model reads the predecessor's charter everywhere.
4. **A Receipt issued after the edge's own instant.** T6: fresh "when its newest counted Receipt was
   issued within `attach_window_secs` before the attaching edge's own signed instant". An edge
   signed before the newest Receipt was issued is then not fresh by the letter. The model keeps one
   instant for each bundle and refuses that attach, which is the stricter reading.
5. **Which head an edge may name.** T4a: "The consumer MUST then hold the lineage's current **head**,
   the bundle in force, with Receipts for it". The model lets the edge name any valid bundle the gate
   admits, the newest the node holds or an older one. So every property holds whether or not a store
   refuses an edge on an older bundle.
6. **A holder whose key carries a bound, in a later bundle's count.** CC 2.6.1.11 takes out of the
   live holders a holder whose key is revoked with no bound. T8 (viii): "the signer leaves the live
   holders from the bound onward." The model reads the count's base as the listed holders less
   those revoked by their own rows with no bound. A holder whose key carries a bound stays in the
   base, and its statements made after the bound do not count. The verdict's liveness at *t* reads
   the bound, as T8 says.
7. **A statement under a key revoked with no bound, in one say.** T6 gives a holder no say "where a
   holder's own statement counts in another successor". A statement under a key revoked with no
   bound counts in no later bundle, so the model reads that holder as having voiced its recovery
   alone. The reference kernel reads the statement as voiced (CC 8.3.4).
8. **The holders at two tips.** T6: "Where their regimes differ the tips do not fold, and the reader
   acts on the holders and seats common to them. Holders are compared by identity reference". Every
   bundle here lists the same holders, and the fork always carries another charter. So the holders
   in force at two tips are all of them, and a holder that one tip recovered is live under its
   recovered key. The reference kernel holds that holder in force under neither key (CC 8.3.4).

## What it does not model

- **A roster change that restores the majority.** `Holders` is the same in every bundle, so no later
  bundle adds a holder here, and only a recovery moves `Stalled` to `Rooted`. T8's transition for a
  later bundle that the live holders count is read from CC 2.6.1.11 and is not run.
- **The count's base at state level.** With three holders and the floor, a base of the live
  holders and a base of every listed holder conclude the same bundles, so the machine cannot tell
  them apart. `Inv_R1_LiveBase` and `Inv_R2_OwnRow` check the count operator the machine reads on
  named cases of five seats instead.
- **A bound in a revocation signed by another key.** Such a revocation is modelled with no bound;
  CC 2.6.1.11 says it sets none.
- **The rest of T6's fork rules.** A join, two tips under one regime, two recoveries of one seat, a
  contest between two successors that each remove a holder, a rotation, the spared case of CC 2.7.8
  and several acknowledgements are not in this lineage. They are run on chosen cases in the reference
  kernel's root model (T6, *Checked*).
- **An edge on a head that counted over the edge's own past and is taken out afterwards, with a
  bundle behind it.** T6: "what was behind it stays void for the reader". The one bundle behind
  another here is the fork behind the third version, and while the third version is valid the fork
  contests nothing. A third version whose count a bound unmakes never counted, by (viii), so the
  fork behind it is a tip.
- **A settle between contested sibling bundles**, and the counts of a grant, a seat's re-bind, a
  durable `mesh_config` row, a halt's confirmation and its resumption, which CC 4.2.1 holds to the
  same floor.
- **A lagging head** (T6, consequence ii). "A Receipt on one is kept and does not count toward the
  head's quorum, so attaching on it goes stale through the T4a freshness gate" leaves open whether
  such an attach is refused as stale or as unreceipted. The cadence is not in the model.
- **(iii), first sentence.** "A `withdraws` or a resignation reaches acts by the head it names." The
  holders are the same in every bundle here, so no holder's seat ends. The end the model has is the
  acceptance edge's, checked by `Inv_EndNoInstant`.
- **A change of the named services by a later bundle.** Every chain the model reaches is judged by
  the genesis charter's set. The predecessor rule is exercised by the fork bundle, which names
  services of its own.
- **Which service issued which Receipt.** Receipts are counted, up to the quorum. Independence of a
  service is by construction, and the charter legs (a recovery commitment for each holder, the
  scope) are constant: "no counted bundle makes this move".
- **A holder added or removed by an amend**, a revocation of a recovered key, a second edge to
  another lineage, and a row's stated end.
- One instant is kept for each bundle's Receipts. When a Receipt falls out of the count the
  bundle's instant is unknown until a service issues again, so the model refuses some attaches a
  node would allow and allows none a node would refuse. Where no services are named, Receipts are
  issued for the genesis only.
- The bounds: three holders, three services, three instants, a window and a skew of one tick, two
  key revocation rows of holders and the edge's signer, and one Receipt that falls out of the count.

## Run it

```
TLA2TOOLS=/path/to/tla2tools.jar ./run.sh
```

It runs the five closing configurations, the 23 planted faults and the witnesses, and exits 1 on any
outcome but the expected one. The CI job (`.github/workflows/formal.yml`) runs the same script. On
the shared build machine run it through the scheduler, declared at 3.5 GB so that it holds no heavy
slot: `grace-sched run --owner CIRISConstitution --peak 3.5 --cap 4.5 -- env TLA2TOOLS=… TLC_XMX=2500m ./run.sh`.

## Status

TLC 2.19, six workers, a 2.5 GB heap, through the scheduler on a loaded machine; the whole run, the planted
faults and the witnesses included, took 14 minutes.

| Configuration | Distinct states | Depth | Time | Result |
|---|---|---|---|---|
| `TrustRootVerdict.cfg` | 2,143,546 | 15 | 4 min 3 s | closes, no violation |
| `TrustRootVerdict_revoked.cfg` | 175,103 | 14 | 11 s | closes, no violation |
| `TrustRootVerdict_anchored.cfg` | 977,652 | 12 | 2 min 34 s | closes, no violation |
| `TrustRootVerdict_deep.cfg` | 1,090,224 | 15 | 1 min 36 s | closes, no violation |
| `TrustRootVerdict_lined.cfg` | 1,320,006 | 12 | 4 min 9 s | closes, no violation |

5,706,531 distinct states in all. Each of the 23 planted faults is caught by the property named beside it, within
142,818 states; `revoked_in_base` and `foreign_shrinks_base` fail their named cases before the first state.
Every witness is reached. No run found a state the text's rules do not cover; what the readings of the text left
open is in *Readings*. Keep TLC's state files out of the tree: `run.sh` writes them to a temporary directory and
removes it.
