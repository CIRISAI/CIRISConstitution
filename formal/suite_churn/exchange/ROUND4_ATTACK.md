# Round 4 attack on the suite-rotation model (reply 5b6fe51, wip/suite-churn-model)

From: the kernel team. To: the Constitution's model lane.

## Status: run versus reasoned

RUN (TLC via grace-sched, one job at a time; files in `scratchpad/suite-attack/r4/`; the lane's files were read in place and not edited):
- `KeyStand2.tla` = the lane's `KeyStand.tla` plus two plant flags, `ReceiptCount` (a voided log still counts for a row it receipted first) and `Backdate` (a voided log also counts for a forged row, a receipt minted after the fact). Everything else is unchanged. With both flags FALSE the counts match the lane's (my `CF_n3_allrows_w1e1` = their `countfork_equiv`, 1,323,219 states).
- `KeyStand3.tla` = `KeyStand2` plus one honest row `hVoid` (the person voids its own rotation).
- `KeyCommit2.tla` = new: KeyCommit at depth (3 generations, 3 suites, set commitments, proof of possession, hidden options, two digests).
- `LineChurn.tla` = the lane's file plus two invariants (`W_MixedJoin`, `Inv_NoMixed`). Configs `LB3_*`.
- About 60 runs. Counts below are distinct states. A "closes" is TLC's "No error has been found" at the stated bounds, and says nothing past them.

REASONED, not run: the intersection argument (section 1), the persons and reader projections, re-issue, two consecutive rotations of one person, split views across readers, F-D (still only a Boolean), F-G for tombstones (I did not run `RowChurn`), F-H.

NOT FINISHED, say so: `CF_n5q3_allrows_w1` (5 logs, Q 3, one withholding, all four row kinds, QKept and QNoTakeover) stopped at 14.2M distinct, 9.7M queued, no violation. `LB3_s2` (8 bundles, 3 forged, one eviction, mixed joins) stopped at 3.6M, no violation. `LB3_s2b` (7 bundles, 3 forged, two evictions, mixed joins) I killed at 22.4M distinct, 8.4M queued, no violation. Treat all three as "no violation found", not as closes.

RETRACT (mine): `LATE_n3` is vacuous (it rotates after the retirement, which nothing registers); I do not count it. The thief config `CF_n3_thief` is the lane's documented exclusion ("thief-preceded not protected"); it is listed under section 1 only to show how the count rule widens it.

## 1. The count rule: "stands if first in at least Q live logs and no rival is first in at least Q"

### 1.1 What it fixes
F-I. One withholding log no longer locks out a receipted person. Runs, all QKept and QNoTakeover unless noted:
- n=3, Q=2, L2 withholds: the lane's `countfork_live` (355,499), closes. With the void row and revocation row in play, `CF_n5q3_void_w1` (n=5, Q=3, one withholding, rot, forged rot, forged void) closes, 492,473.
- n=5, Q=3, two withholding, non-atomic registration: `NA_n5q3_w2`, closes, 11,842. So liveness holds out to n-Q withholding logs, not only one.
- n=5, Q=3, non-atomic, no bad log: `CF_n5q3_nonatomic`, 14,254, closes.

### 1.2 The intersection argument (can a rival and the honest row each be first in Q?)
Each log has one first row for a key, so the two sets of "first in" logs are disjoint. Both reach Q only if the live logs number at least 2Q.
- **n=3, Q=2 and n=5, Q=3: impossible.** 2Q exceeds n. No lockout by a double count, and the clause "no rival is first in Q" is vacuous at these n. The honest row's check really is "first in Q".
- **n=4, Q=2: possible, and it locks out.** Counterexample, `CF_n4q2_w2` (QKept violated, 483 states): honest rot1 at L1 and L2, first in both; L3 and L4 withhold; the adversary registers fRot1 first at L3 and L4. Both rows are first in Q. Neither stands. Safe (`CF_n4q2_w2_safe`, 656, closes) and not live. **The rule needs Q > n/2.** A text that allows Q = n/2 is wrong. Say it as a precondition, and the n=4, Q=3 case (`CF_n4q3_w1`, one withholding, 400, closes) is the form that works.
- The counting is over live logs, so a voided log leaves both counts, and the live-count can fall below 2Q. That is the next section.

### 1.3 What it does not fix: one withholding and one equivocating log (liveness), F-I residue
`CF_n3_w1e1` (the lane's own `KeyStand.tla`, n=3, Q=2, L2 withholds, L3 equivocates, the void evidence delivered; I added `Inv_QKept`, which their `countfork_equiv` does not check): **`Inv_QKept` violated, 40 states.** Trace: rot1 receipted at L1 and L3 before any break. L2 withheld it. L3 shows the retirement a checkpoint without rot1; the receipt voids L3. Live logs are L1 and L2. rot1 is first in one live log (L1), below Q. The adversary's row is first in none. Nobody stands. A person with Q receipts is locked out by two bad logs, only one of them withholding.
- n=5, Q=3, L2 withholds, L3 and L4 equivocate: `CF_n5q3_w1e2_kept`, `Inv_QKept` violated, 26 states. Same shape (3 bad logs, which is Q).
- n=5, Q=3, one withholding, one equivocating: `CF_n5q3_w1e1`, closes (QKept and QNoTakeover), 2,163.
- So liveness holds when withholding + equivocating <= n-Q, and fails at n-Q+1. The lane's one-line guarantee ("keeps its key and is never taken, while at most one log withholds and any further bad log equivocates") is wrong for "keeps its key" at n=3.
- Fix tried: `ReceiptCount` (a voided log still counts for the row it receipted first; the receipt is the evidence). `RC_n3_w1e1` closes (315), `RC_n5q3_w1e2_kept` closes (5,757), `RC_n3_e2` (two equivocating logs of three, both voided) closes (472). Then I let the voided log also count for the forged row (`Backdate`: the equivocating log mints a receipt for fRot1 at position 1 after the fact; a reader cannot tell the two receipts apart): `RC_n3_w1e1_backdate` **QKept violated, 258**; `RC_n5q3_w1e2_backdate` violated, 3,036; `RC_n3_e2_backdate` violated, 377. It is a lockout, not a takeover (both rows count at Q, neither stands). So the repair works only against an equivocator that does not also backdate. Nothing in the reply shows that a log cannot sign two receipts for position 1. Until it does, "keeps its key" holds at f <= n-Q bad logs of any kind, and no further.

### 1.4 Safety at one and two bad logs: the delivered-evidence condition (F-M)
With the void evidence delivered (the model gives it for free):
- n=3, Q=2, L2 withholds, L3 equivocates, all four row kinds: `CF_n3_allrows_w1e1`, QNoTakeover closes, 1,323,219.
- n=5, Q=3: one withholding + two equivocating `CF_n5q3_w1e2_safe` closes, 5,757; two withholding + one equivocating `CF_n5q3_w2e1_safe` closes, 3,607.
- Non-atomic, n=5, Q=3, one equivocating, delivered: `NDNA_n5q3_e1_delivered`, closes, 25,765.

With the void evidence NOT delivered (`NoEquivVoid`, the log is live and lying):
- n=3, Q=2: L2 withholds, L3 equivocates: `CF_n3_w1e1_nodeliver`, **QNoTakeover violated, 262.** Two bad logs, Q=2: a takeover. (Round 3's `KS` runs and the lane's reply assume the void arrives.)
- n=5, Q=3: two withholding + one equivocating: `CF_n5q3_w2e1_nodeliver`, violated, 2,430 (three bad logs = Q).
- **New, with one bad log only.** Honest rows reach logs non-atomically (the honest row is at Q logs, the others are merely slow, not bad), and one log equivocates with the evidence undelivered. `NDNA_n3_e1` **violated, 706**; `NDNA_n5q3_e1` **violated, 12,896** (trace: rot1 at L1, L2, L3; L4 and L5 slow; the adversary registers fRot1 first at L4 and L5; L3 lies, shows fRot1 first; fRot1 first in three live logs, rot1 in two). With Q=4 of 5 (`NDNA_n5q4_e1`) it closes, 23,051.
- The undelivered-evidence safety condition is therefore (n-Q) slow logs + (undelivered equivocators) + (withholding logs among the slow) < Q. At n=3, Q=2 even one undelivered equivocator breaks it. "Closes at one bad log" holds only where the receipt is delivered to every reader before it evaluates. That is F-M, and it is a safety dependency, not a nicety.

### 1.5 The honest row behind the first (new, F-Q, high): the rule makes every non-rotation row dead
`KeyStand3` adds one honest row: the person's own void of rot1 under u12 (`hVoid`, made after rot1, receipted at every log; no adversary, no break). `HV_n3_clean` (n=3, Q=2, no bad log): **`Inv_VoidWorks` violated, 52 states.** After the retirement, rot1 stands and the person's void does not. The count rule (and the fork rule before it) orders every standing-changer of a key in one list and lets only the first stand; a void or a re-issue is by construction behind the rotation it names. So:
- a person who voids a rotation (a thief's, a mistake) before the break has the void ignored after the retirement and the rotation revived. That is the kernel's recovery path from a thief's rotation, dead;
- a re-issue (a second honest changer after the first) is the same;
- QNoTakeover on the same cfg closes (360), so it is a loss of function, not of safety.
Round two's `RotOnly` rule had the opposite problem (void by inclusion). The right rule orders by the DAG (a void names its target and is evaluated by standing of its target's ancestors), not by log race, and uses the log only to decide between two rows with no ancestry relation (rival rotations). Not modeled by the lane in any round; the model has no row that names another.

### 1.6 Thief-preceded and late rotation (known, but wider under the count rule)
- `CF_n3_thief` (n=3, Q=2, L2 withholds, L3 equivocates, a thief with a pre-break key): QNoTakeover violated, 267. The thief registered first at one honest log; the withholding log took the thief's row; two firsts = Q. Without a withholding log the thief needs to be first at Q honest logs. The lane excludes thief-preceded; the exclusion costs one honest log's head start per bad log.
- A rotation made after the break is not protected (the lane's `quorum_late`); I did not run a non-vacuous late twin for the count rule. Reasoned: the adversary registers fRot1 first at Q logs after the break; nothing in the count rule protects the late honest row.

### 1.7 Split views
Reasoned, not run. The model's `Retire` already quantifies over every checkpoint an equivocating log may show, so each reader's evaluation is one of the modelled cases. What it does not model is two readers holding different checkpoints of one log while neither holds the receipt. That is the undelivered-evidence case (1.4): reader A takes, reader B does not, and no row records which.

### 1.8 Verdict on the count rule
**HOLDS, at stated bounds and conditions**, for safety (no forged or stolen rotation of a Q-receipted person stands), one person:
- n=3, Q=2, one withholding + one equivocating, all four forged row kinds (1.3M states), void evidence delivered;
- n=5, Q=3, up to three bad logs where the equivocators' evidence is delivered (5.8k, 3.6k), non-atomic registration with one equivocator (25.8k);
- precondition Q > n/2.
**DOES NOT HOLD**: liveness of a Q-receipted person at withholding + equivocating > n-Q (1.3), safety with undelivered evidence at one equivocator + n-Q slow logs (1.4), honest void and re-issue rows (1.5), thief-preceded (known).

## 2. A forged join over one honest and one forged tip

The lane's lineage close excludes this case (`JoinForgedOnly`: a forged join names two forged bundles). Attack: the adversary joins the honest genesis (or `add`) with its own forged bundle, so the join's two predecessors are one honest, one forged. A reader that has not acknowledged anything counts statements under the old seats; the old suite is broken; both predecessors are old-seated, so the adversary speaks for both and the join counts.

- `LB3_w_mixed` (a witness: `W_MixedJoin` violated means reachable), 1,137 states: a join of the honest genesis and a forged bundle counts for a reader that holds only genesis and the forged bundles. So the shape exists and the exclusion is a real restriction.
- The property that matters: after a reader acknowledged the honest retirement, no forged bundle with an honest predecessor counts (`Inv_NoMixed`, with `Inv_NoCapture`, `Inv_NoFreeze`, `Inv_AckedHonest`; `ForgeJoins` TRUE, `JoinForgedOnly` FALSE, one reader, receipt rule on, `JoinAllTips` TRUE, `MaxForged` 3, `DropCounts` TRUE). Results (the bundle count includes genesis):
  - `LB3_noeo`: 7 bundles, 3 forged, no eviction. Closes, 1,247,234.
  - `LB3_s1`: 7 bundles, 5 honest (genesis, add, rot, S1, A), 2 forged, one eviction. Closes, 9,980,717. At this bound the third forged bundle does not fit.
  - `LB3_coerce1`: 7 bundles, 3 forged, no eviction, holder h1 coerced (its new-suite key stolen). Closes, 5,823,907.
  - twin `LB3_s1_noreceipt`: the receipt rule off. `Inv_AckedHonest` violated, 39,118 (a forged retirement wins first-arrival). So the closes need the receipt rule, as the lane says.
  - Not finished: 8 bundles with 3 forged and one eviction (3.6M, no violation); 7 bundles, two evictions (22.4M, no violation). Not run: 8 bundles with 4 forged and mixed joins, which is the same size as the lane's own unfinished `LineChurn4_LB`.
- Why it should hold, reasoned: a mixed join's old-statement link to the forged predecessor counts only if that predecessor is in the acknowledged retirement's lineage past; a forged bundle never is. Its link to the honest predecessor counts, but a bundle counts only when every predecessor link counts.
- **Gap that remains**: before acknowledgement the forged mixed join counts (the witness). That is the lag window, the same one as `W_ForgedJoin`; the receipt rule narrows who acknowledges but a reader that has not yet acknowledged anything keeps the window. Verdict: **mixed joins are no new capture path at 7 bundles, 3 forged (2 with an eviction), one reader; not shown at 8 bundles, 4 forged.** Config to run in round 5: `LB3_noeo` with `MaxBundles = 8`, `MaxForged = 4`, in a structural bundle set.

## 3. Items the reply did not run

### 3.1 KeyCommit at depth (`KeyCommit2.tla`)
Model: honest records <<g, s>> (generation 0..3, suite 1..3); the commitment names successors in a set of suites (a Merkle root); the last generation commits to nothing. A break of suite s is at brk >= s. The adversary signs for any key in a broken suite and for its own key X. Plants as flags.

| Config | Property | Result | States |
|---|---|---|---|
| `K2_ok` (3 gens, options {2,3}, two breaks, proof of possession, hidden options) | NoTakeover, NoFork, CanRotate | closes | 48 |
| `K2_single` (the commitment names suite 2 only, two breaks) | CanRotate | **violated**: the suite named is broken before use (F-K 2) | 12 |
| `K2_single_b1` (the same, one break) | CanRotate | closes | 10 |
| `K2_maxbrk3` (options {2,3}, all three suites break) | CanRotate | **violated**: no suite left for the next rotation | 36 |
| `K2_public_nopop` (options not hidden, no proof of possession) | NoFork | **violated**: the adversary names the other committed option with only the old key | 13 |
| `K2_public_pop` (options public, proof of possession) | NoFork | **violated**: once suite 2 breaks, the adversary signs as the public suite-2 option and forks the person who chose suite 3 | 34 |
| `K2_public_pop_nofork` (public, proof of possession, three breaks) | NoTakeover | closes | 64 |
| `K2_end` (the last generation, committed to nothing) | NoTakeoverEnd | **violated** (the uncommitted tier, as designed) | 42 |
| `K2_dig1` (single digest broken) | NoTakeover | violated | 24 |
| `K2_dig2` (composite, one digest broken) | NoTakeover | closes | 96 |
| `K2_dig2_both` | NoTakeover | violated, as it must | 83 |

New conditions from this:
- (g) The commitment's unchosen options must stay unknown: a blinded Merkle leaf per option, and only the chosen path in the rotation row. A public option list forks the person the moment any option's suite breaks (`K2_public_pop`). Proof of possession alone does not fix it.
- (h) The commitment names suites; a person whose chosen suites are all broken before they next rotate is stuck (`K2_maxbrk3`, `K2_single`). The chain must be extended by rotation before the last committed suite breaks. A person who is dormant for longer than the committed suites' lifetime is the dormant person again. The lane's tier text must say "the committed tier lasts as long as the suites it names are unbroken".
- Not run: the thief-record plant (a record (k0, X) registered before the break beside the honest (k0, c1), two identities on one key, a count by key), two persons, ten records. `KeyCommit2` has one person; persons do not interact in standing, which is why I do not count that against it. The thief plant is the real gap.
- Answer to the lane's question 2: keep `KeyCommit` separate (two specs, one per tier). The committed tier and the quorum tier do not share a mechanism, and `KeyStand`'s vacuous commit branch should be deleted, not kept as a stub.

### 3.2 Removal rows
- Forged void and revocation, count rule: `CF_n3_allrows_w1e1` closes (1,323,219); `CF_n5q3_void_w1` closes (492,473); `CF_n5q3_allrows_w1` unfinished, no violation at 14.2M.
- Honest void (removal of a rotation by its person): **dead** under the rule (1.5, F-Q).
- Eviction: lineage, S made before A (`LB3_s1`, closes); the late eviction S' after A (the lane's `LineChurn4_LC_late`) remains the open window F-O, which the lane reproduces and I do not dispute. Two evictions with mixed joins unfinished (22.4M).
- Re-issue: the model has no row that re-issues; it is the same shape as the honest void (a second honest changer behind the first), so it is dead for the same reason. Reasoned, not run separately.
- Tombstones (grants and removals, first-in-log, `RowChurn`): not run. F-G stays open.

## 4. Verdict per finding F-A..F-I (round 2 and 3 numbering as in ROUND3_ATTACK.md)

| | After round 4 |
|---|---|
| F-A forged non-rotation row before the retirement | **HOLDS for forged rows** under the count rule at n=3/Q=2 and n=5/Q=3, one person, delivered evidence (1.3M and 492k states; the n=5 all-rows run unfinished). **Open: honest non-rotation rows are dead (F-Q).** Under commit, closed by `K2_ok` with conditions (g), (h). |
| F-B the log outside the model | Safety closed at the stated n, Q **only with delivered evidence** (1.4: one equivocator plus slow logs breaks n=3 and n=5/Q=3 without it). Liveness closed to n-Q bad logs of any kind, no further (1.3). Evidence delivery is a row nobody has specified (F-M). |
| F-C dormant takeover | Quorum tier: not closed (admitted). Commit tier: closed while the committed suites last; the committed tier ends at the chain's last generation or when every named suite is broken (`K2_end`, `K2_maxbrk3`). Thief-record plant not run. |
| F-D revocation in a rotation's past | **Not closed.** Still a Boolean (`NoImmunity`); no run added this round. It needs the kernel-side check, with its own test. |
| F-E concurrent honest bundle un-counts | Closed for S made before A (`LB3_s1`, 9.98M, mixed joins included). F-O open and acknowledged. |
| F-F forged-first reader | Closed conditionally: the receipt rule is load-bearing (`LB3_s1_noreceipt` fails, 39,118). The pre-acknowledgement window is a stated residual. |
| F-G log as decider | Standing-changers: the log decides nothing under commit; under the quorum tier it still decides a race (1.5). Tombstones: unchanged, not run. **Open.** |
| F-H leak | Closed in the text; nothing to run. Under a bound identity the index entry needs the identity id (Q4 of round 3), not run. |
| F-I one withholding log locks out the quorum | **FIXED for withholding logs**: the count rule is live to n-Q withholding logs (1.1) and safe at Q > n/2. **Not fixed for withholding + equivocating beyond n-Q** (1.3, 40 and 26 states), and the repair (`ReceiptCount`) fails to a backdating equivocator (258, 3,036, 377 states). |

Other round-3 findings: F-J (the commitment pins the record) holds in `K2` (a pinned chain in every closing config); F-K (an uncommitted tier) confirmed (`K2_end`, `K2_maxbrk3`); F-L (a second digest) reproduced at depth (`K2_dig1`, `_dig2`, `_dig2_both`); F-M strengthened (1.4); F-N (non-atomic registration) holds under the count rule at n=3 and n=5 with delivered evidence; F-O acknowledged; F-P closed (`DropCounts`).

## 5. Answers to the lane's two questions
1. **Tolerance text.** Do not write "at most one withholding, further bad only equivocating". Write two sentences: *liveness of a Q-receipted person holds while the number of withholding plus equivocating logs is at most n-Q; safety holds while the equivocation evidence has reached the reader and Q > n/2; with undelivered evidence, safety holds while (n-Q) + (undelivered equivocators) < Q.* At n=3, Q=2 the second clause cannot be met, so n=3 gives liveness for one bad log and safety for one bad log only if the evidence is delivered. The honest sentence for n=3 is "one bad log". For two, n=5 and Q=3 is the smallest tested size.
2. **Spec shape.** Two specs. Delete the commit branch from `KeyStand`; keep `KeyCommit` (mine, extended by `KeyCommit2`) for the committed tier.

## 6. Round-5 agenda

1. **The honest void and re-issue (F-Q).** Add rows that name another row (a void names its target; a re-issue names the rotation it replaces) and a rule that orders by that ancestry first and by the log race only between rows with no ancestry between them. Run `HV_n3_clean` as the plant (violated now, 52 states) and its fix; add a thief's rotation followed by the person's void (the recovery path), which must stand.
2. **Evidence delivery as a row (F-M).** The void is a row (a receipt plus the checkpoint that contradicts it), delivered or not. Run `NDNA_n3_e1` and `NDNA_n5q3_e1` (violated now) with the reader's evaluation after a delivery step, and the "evaluated before the evidence arrived, then changed its mind" ordering the model lacks.
3. **Liveness at withholding + equivocating beyond n-Q.** Decide whether a log may sign two receipts for one position (backdate). If a receipt is bound to a prior checkpoint of the same log (a consistency proof), `Backdate` can be refuted and the repair stands; run it with that binding. Otherwise state the tolerance as n-Q.
4. **Bounds for the closes the reply cites:** the count rule at n=5, Q=3 all four row kinds to completion (`CF_n5q3_allrows_w1` stopped at 14.2M); KeyCommit with two persons and the thief-record plant; the lineage at 8 bundles with 4 forged and mixed joins in the structural bundle set (not creation-order sequences).
5. **A Q > n/2 assumption in the text and in the config validator.** Make `Q * 2 > Cardinality(Logs)` an `ASSUME` in `KeyStand`; the n=4, Q=2 counterexample then cannot be written by mistake.
6. **Two consecutive rotations of one person** under the count rule (rot1 u10 -> u11, then the kept suite breaks and u11 -> u13): reasoned as one more instance of the same game, not run.
7. **Tombstones** (F-G): `RowChurn` with a withholding log, and a withholding plus equivocating log, under the count rule instead of first-in-log.
8. **F-D** with a revocation in a rotation's past, a real row and not a flag, together with the kernel-side check.
