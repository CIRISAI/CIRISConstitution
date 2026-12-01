# Round 5 attack on the suite-rotation model (lane reply 5219ed1, wip/suite-churn-model)

From: the kernel team's adversarial reviewer. Files: `scratchpad/suite-attack/r5/`. The lane's files were read in place and not edited. Nothing was committed, pushed or sent out.

## Status: run versus reasoned

RUN (TLC, every job through grace-sched, one at a time, `--peak 3`; counts are distinct states; "closes" is TLC's "No error has been found" at the stated bounds and says nothing past them):
- `KS5_enables` replayed with the lane's `KeyStand.tla` (copied unchanged): violated, trace read to the end.
- `KS6.tla` = the lane's `KeyStand.tla` plus three constants and nothing else: `R` (receipts the person holds before it counts itself protected; `QB` counts `>= R`, the reader's threshold stays `Q`), `RevRule` ("whatever" = the lane's rule, "precedes" = a forged revocation ends a winner only if it precedes the winner in `Q` live checkpoints), `VoidSigner` ("old" = the lane's void; "new" = the void is signed by the rotation's kept-suite key, so a forged void of an honest rotation cannot be made). New invariants `Inv_QKeptAll`, `Inv_QNoTakeoverW` (checked only after the evidence), `Inv_VoidWorksNew`. Configs `A*`, `B*`, `D*`.
- `Chain.tla` = new: two consecutive rotations of one person (hop 1 evaluated at the A-retirement checkpoint, hop 2 at the B-retirement checkpoint, an equivocating log free to lie differently at each), count rule per hop, a void that ends and never enables, hop 2 standing only on a standing hop 1. Configs `C*`.
- 24 runs in all.

REASONED, not run: the intersection argument (section 3.1), the (Q, R) liveness arithmetic beyond the runs, backdating, tombstones as voids, the two-key identity recovery, CALM in the evidence ordering, every kernel-facing item.

NOT RUN, say so: tombstones as a separate spec (mapped onto voids, section 4); backdating (no log model with two receipts for one position exists in either spec; section 3.4); the larger bounds the lane skipped (n=5, six rows; two persons; the lineage at 8 bundles with 4 forged). Round 4's three unfinished runs are still unfinished.

## 1. Our F-Q fix, "a void lets a later rotation take the voided one's place": the takeover is real

`KS5_enables` (the lane's spec, rows `rot1`, `fVoid`, `fRotN`, n=3, Q=2, no bad log, `VoidRule = "enables"`): `Inv_QNoTakeover` violated. My run found it at 3,077 distinct states when it stopped (the lane counts 2,396 at the violation; same shape, different worker order).

Trace, read in full: `rot1` is made before the break and receipted at L1, L2, L3. Break. The adversary makes `fVoid` (a void of `rot1`, signed under the broken old suite) and `fRotN` (a rotation naming `fVoid`), and registers both at L1 and L2. Retire. `fVoid` is in 2 live checkpoints = Q, so `rot1` is ended; `fRotN` is the only generation-1 rotation naming the void, so it wins the ended place. A takeover of a person with a Q-receipted rotation, and no log is bad.

Is it an artefact of the encoding? I checked the three places an encoding could have cheated:
- the adversary's rows are made only after the break and registered only before the retirement (the same discipline as every forged row in the model);
- a void needs Q live checkpoints and nothing else, and an honest void needs no more, so the model is not stricter on the forgery than on the honest row;
- there is no honest generation-1 rival, but none is needed to be fair: the honest person did nothing, and a reactive honest re-rotation cannot be first in Q behind a pair the adversary registered in one go.

Why it is not an encoding accident, and why I concede: the pair (void, successor naming the void) is a second rotation signed only under the broken suite. A first rotation is protected because it can be ordered against a rival (first in Q receipts before the break). A second-stage row has nothing to be ordered against: its target is already the winner, so by construction it sits behind it. The honest recovery triple (thief's rotation, U1's void, U1's re-rotation) and the forged triple (U1's rotation, forged void, forged re-rotation) are the same graph; the only difference is the time of the break relative to the first row, and no reader sees the break. So any rule that lets a void enable a successor in the uncommitted tier lets the adversary re-rotate any person it likes after the break. **Concede: F-Q's "enable" fix is a takeover and is withdrawn.** The lane's "a void ends, never enables" is the only safe form of a void in this tier, and the argument is a one-liner: *anything signed only under a broken suite that the log cannot order against a rival must not create standing.*

## 2. "A void ends, never enables"

Runs at `KS6`, n=3, Q=2, R=2 unless stated.

### 2.1 Does it restore honest voids (F-Q)? Yes, but a forged void ends honest rotations too
- The lane's `KS5_void_removes` closes `Inv_VoidWorks` and `Inv_QNoTakeover` (49,915). With `hVoid` made by the person, the rotation it names does not stand. The honest void works.
- The price is the lane's own `W_ForgedVoidEnds`, and it is larger than "a loss of function" reads. `A1_forgedvoid_kept` (rows `rot1`, `fVoid`, no bad log): **`Inv_QKeptAll` violated, 94 states.** Anyone holding the broken-suite key `u12` can, between the break and the retirement checkpoint, register `fVoid` at Q logs and end any Q-receipted rotation. A void has no race, so the person's receipts give no protection against it at all. The quorum tier protected a rotation against a forged *rotation*; against a forged *void* it protects nothing.
- It composes down a chain: `C5_chain_voidkills` (`Chain.tla`, rows `rot1`, `rot2`, `fv1`): `Inv_KeptAny` violated, 283 states. One forged void of `rot1` leaves `rot2` with no standing predecessor, so the person's whole chain dies, however many later rotations it holds.
- Dead is not taken (no row fills the ended place; `Inv_QNoTakeover` holds on every void run). But a person whose rotation is ended is bricked, and that is a denial of service for every Q-receipted person in the world, for anyone with the broken suite. I call this a finding, not a footnote: **F-R (new, high): in the uncommitted tier a forged void is a universal DoS.**
- **A repair that closes it, run:** the void is signed by the rotation's own kept-suite key (the key the rotation rotated *into*), not by an old-suite key. The adversary has no such key, so no forged void of an honest rotation exists; it can only void its own forged rotations (harmless). `A4_new_all_w1` (n=3, Q=2, one withholding log; rows `rot1`, `fRot1`, `fVoid` unmakeable, `fRev1`, `hVoid`): `Inv_QKeptAll`, `Inv_QNoTakeover`, `Inv_VoidWorksNew` close, 50,758. `A5_new_all_w1e1_safe` (one withholding, one equivocating, evidence delivered): `Inv_QNoTakeover` and `Inv_VoidWorksNew` close, 265,062. An honest void of the person's own rotation then needs no Q receipts and no log: a signature chain. It ends monotonically.

### 2.2 Does it reopen the thief-recovery path? No, and the new-key void closes it for good
- `KS5_thief_recovery` (the lane's) violates `Inv_RecoveryRotates` (1,114): under "ends, never enables" U1 voids the thief's rotation but cannot re-rotate in this tier. Confirmed by the lane's own run.
- With the new-key void a thief's rotation can be voided only by the key it rotated into, which is the thief's. So the person cannot void a thief's rotation either: **thief-preceded is not recoverable in the uncommitted tier, by any void.** That matches the lane's documented exclusion ("thief-preceded not protected") and it should be said in those words rather than "U1 can end the thief's rotation". The "can end" is true only of the old-signed void, which is exactly the forgeable one.
- Can an honest person still recover from a stolen key that rotated first? Only outside the single-key uncommitted tier. Reasoned, not run: a person with two keys on one roster (`u10` stolen, `u12` not) rotates `u12` in the quorum tier (its own race, which the thief did not touch) and the identity's key set becomes `{u12's rotation}`; `u10` is simply not in it. That needs the identity (the roster), not the key, to be the unit of standing, which is the kernel item in section 6. A person with one key and a thief ahead of it is the dormant person.

### 2.3 Is "ends" monotone and CALM, against a forged void, in both orderings?
- Order of arrival does not matter to the set the reader computes: `Winner0` does not depend on voids, and `Ended(w)` is a union over voids present. Late void: it only removes `w` from the successor set, and `Winner0` is unchanged, so nothing takes the place. For a **new-key void**, monotone in rows and CALM: a union of signed rows, no log, no Q. The safe direction holds in both orderings (void before its target is seen: it names a row id the adversary can only know after the row is public, and ends it on arrival; void after: it ends it).
- For an **old-key void** the set is monotone in the *rows* but not in the *evidence*: `InQ(v)` counts live logs, and a log voided by late evidence drops out of the count, so a void that ended a rotation can un-end it when the evidence arrives. That direction is the safe one (a forged void forgets), so non-monotonicity here costs nothing on safety, but it means the reader's verdict is not append-only, and any cached "ended" has to be recomputed on evidence. Same for `Winner0`, which also depends on `Live`.
- Late forged void, ordering 2 (the void registered after the retirement): not in any checkpoint, so it counts for nothing under the old suite. Under a new-key void it is forged-proof anyway.
- **F-D, the forged revocation, shows the model's other rule is unsafe in the same way.** The lane's `Ending` ends a winner for a forged `fRev1` "whatever it is". `A2_rev_whatever` (rows `rot1`, `fRot1`, `fRev1`): **`Inv_QKeptAll` violated, 391 states.** That is F-D reopened: a forged revocation of `u10` in a later rotation's past ends the rotation and, by the chain, everything after it. Fix, run: a revocation ends a rotation only where it precedes it in Q live checkpoints (a revocation has a position, so unlike a void it can be ordered). `A3_rev_precedes`: closes, 3,487; `A6_rev_precedes_nonatomic`: closes, 16,887. Reason it works: the honest rotation is first in Q live checkpoints, the adversary's revocation is later in all of them, and a revocation positioned before the rotation is exactly what protects the person from a thief. It composes: a forged revocation of `k0` cannot end `rot2` through `rot1`, because it cannot end `rot1`.

## 3. The bound Q > (n + e)/2

### 3.1 The intersection argument: it holds, once the receipt count is separated from Q
Let the person hold `R` receipts when it counts itself protected, `n - R` logs lack the honest row (withholding, slow, or not yet reached), and `e` logs equivocate (undelivered evidence: each may show the adversary's row first and drop the honest one).
- The adversary's row can be first in at most the `n - R` logs that lack the honest row plus the equivocators among the holders, so at most `(n - R) + e` logs. The honest row is not taken while `(n - R) + e < Q`, i.e. `R > n - Q + e`.
- The lane's rule is the case `R = Q` (the person stops at Q receipts): `n - Q + e < Q`, i.e. `Q > (n + e)/2`. The lane's rule is right for that case and wrong only in treating `R = Q` as given. **`Q` is the reader's threshold; `R` is the person's receipt target; they are different numbers.** Runs, `NonAtomic`, `EvidenceStep`, checked before the evidence, `Inv_QNoTakeover`:

| config | n | Q | R | e | prediction `(n-R)+e < Q` | result | states |
|---|---|---|---|---|---|---|---|
| `B1_R3_n5q3_e1` (= the lane's `KS5_evid_n5q3`) | 5 | 3 | 3 | 1 | 3 < 3 no | violated | 16,040 |
| `B2_R4_n5q3_e1` | 5 | 3 | 4 | 1 | 2 < 3 yes | closes | 39,722 |
| `B3_R4_n5q3_e2` | 5 | 3 | 4 | 2 | 3 < 3 no | violated | 29,126 |
| `B5_R5_n5q3_e2` | 5 | 3 | 5 | 2 | 2 < 3 yes | closes | 89,151 |
| `D1_n5Q4_e2` | 5 | 4 | 4 | 2 | 3 < 4 yes | closes | 93,364 |
| `D2_n4Q3_e2` | 4 | 3 | 3 | 2 | 3 < 3 no | violated | 9,225 |
| `D3_n4Q3_e1` | 4 | 3 | 3 | 1 | 2 < 3 yes | closes | 8,307 |
| `D4_n4Q3R4_e1` | 4 | 3 | 4 | 1 | 1 < 3 yes | closes | 7,649 |

Every prediction matches (8 of 8). Atomic registration (the person registers at every log that accepts) is the case `n - R = w`, the withholding logs, and gives `w + e < Q`; `C4_chain_e1_nodeliver_check` (atomic, one equivocator, undelivered evidence) closes, 214,651, and `C3_chain_w1e1_safe` (w=1, e=1, n=3, Q=2: `w + e = 2`, not `< 2`) is violated before the evidence, 4,407, as the formula says.

### 3.2 The liveness cost: Q=4 at n=5 tolerates one bad log of any kind, and the (Q, R) split does better
- Liveness of a `R`-receipted person needs `R - e >= Q` honest holders left (an equivocating holder shows the row dropped, or is voided and leaves the count). So `e <= R - Q`.
- The lane's n=5, Q=4 (R=4): `e <= 0` with an equivocator among the holders. `B6_Q4_n5_e1` (n=5, Q=4, R=4, one equivocator): **`Inv_QKept` violated, 183 states.** Safe without waiting for the evidence (`Inv_QNoTakeover` closes) and not live: **n=5, Q=4 tolerates one withholding log and no equivocator, or one equivocator and no withholding log. Not one of each.** The lane's tolerance sentence ("liveness holds while withholding plus equivocating <= n - Q") is wrong at Q=4: it is `n - Q = 1`, but the equivocator also has to be absent from the holders because the person has only Q receipts. In general the Q > (n+e)/2 rule buys e of safety by spending e of liveness twice.
- The better trade, `Q = 3, R = 4` at n=5: `B2_R4_n5q3_e1` closes both `Inv_QNoTakeover` and `Inv_QKept` with one equivocator, undelivered evidence (39,722). At fixed R=4 it tolerates one withholding plus one equivocating log (run: one equivocator; the withholder is a log the person did not reach, so it is covered by `n - R = 1`); two equivocators need R=5 (`B5`), which tolerates no withholder. The mix a person can survive is set by the R it chose. `B3` and `B4_R4_n5q3_e2_live` (violated, 274 states) show the edge: two equivocators with R=4 fail both ways; `B5` (R=5) closes safety and liveness at e=2 but then no withholding log is tolerated (`n - R = 0`).
- So the tolerance statement is a pair: the person collects `R` receipts, the reader requires first-in-`Q`. Safety without waiting needs `(n - R) + e < Q`; liveness needs `e <= R - Q` and `w <= n - R`. For n=5, Q=3 the choice `R = n - w_max` gives `w_max + e < Q` and `w_max + e <= n - Q` together: two bad logs of any mix. That is strictly better than Q=4 at one.
- **Waiting for the evidence, run, is liveness-bounded and keeps Q > n/2:** `B8_wait_n5q3` (n=5, Q=3, R=3, one equivocator, the verdict evaluated only after the evidence step): closes, 44,420, against `B1` violated at the same bounds. The cost is that the reader holds a verdict "pending" until the evidence or a timeout. Whoever gives the evidence is the person (its receipts) or a witness (a cosigned checkpoint); a person offline for the whole window cannot object and is then the dormant person for that retirement. So waiting is a safe, bounded-liveness *add-on* to the `R` rule, not a substitute; its timeout is a policy the charter has to set, and a model cannot set it.

### 3.3 Two consecutive rotations (`Chain.tla`)
n=3, Q=2, each hop at its own checkpoint, an equivocator free to lie differently at each:
- `C1_chain_clean` (all five rows, no bad log): `Inv_NoTakeover`, `Inv_Kept` close, 231,065.
- `C2_chain_w1` (one withholding log; `Inv_Kept1` for hop 1): closes, 627,075.
- `C4` (one equivocator, atomic, evidence undelivered): closes, 214,651; `C3b_chain_w1e1_evid` (one withholding, one equivocating, evidence delivered): closes, 699,891; `C3` before the evidence: violated, as 3.1 says.
- Reading: safety composes by hop (a forged row would have to win a race at one checkpoint, and each race is the one-hop game). The chain adds exactly one new thing, the void/revocation of an early hop kills every later hop (`C5`, section 2.1), which is F-R again. **Not run:** two honest rotations with the second made after the first suite's break and registered at non-atomic logs; a bad log counted across both hops at larger n. The composition argument covers them but the run does not.

### 3.4 Backdating: the lane's reduction is right for safety and does not extend liveness
No spec here carries two receipts for one position; I did not model it. Reasoning: two signed heads of one log at one size, with different leaves, are portable evidence, so a backdating log is an equivocating log whose evidence must be delivered, as the lane says. Safety is then the section 3 rule. For liveness, a voided log's order of the honest row and the backdated row cannot be known (both receipts are validly signed by it), so a voided log can count for neither row, and tolerance stays at `e <= R - Q`; round 4's `RC_*_backdate` stands. An independent time anchor (a witness cosignature on the head) would break the tie; that is a charter item, outside the model.

## 4. Tombstones under the count rule (F-G)
Not run as a separate spec. A removal row (a tombstone of a grant) is a void: it names its target, it sits behind it by construction, and it has no race. So it is subject to the same dichotomy:
- signed under the broken suite: forgeable, ends honest grants (`RowChurn_w_forgedremoval`, the lane's witness, and `A1` here); fail-closed removal makes it a DoS on every grant;
- signed by the grantor's kept-suite key (the key of the re-attestation `reA` / re-issue `gN`): unforgeable, monotone, needs no log.
So F-G for tombstones reduces to: a removal needs the grantor's kept-suite key, and a grant that was never re-attested under a kept suite cannot be removed after the break (it dies with the suite, which is the lane's fail-closed). The rows `w` and `fw` of `RowChurn` under the count rule would show nothing the voids do not. This is reasoned from the void runs, not run on `RowChurn`.

## 5. Verdicts, F-A through F-Q

| | After round 5 |
|---|---|
| F-A forged non-rotation row before the retirement | **HOLDS for forged rotations and revocations under the count rule** at n=3/Q=2 (one withholding, one equivocating, all four row kinds, 1.3M, round 4; and with the revocation rule "precedes" and new-key voids, `A4`/`A5`, 50k/265k). **Forged voids: DOES NOT HOLD for the old-key void (F-R)**; holds with the new-key void. |
| F-B the log outside the model | Safety holds at `(n - R) + e < Q` without waiting, `Q > n/2` with the evidence (section 3.1, 8 of 8 configs). Liveness at `e <= R - Q`, `w <= n - R`. The lane's tolerance sentence is wrong at Q=4 (section 3.2). |
| F-C dormant takeover | Quorum tier: not closed (the lane agrees). Committed tier: closed while the named suites last (`KeyCommit2`, round 4). Unchanged. |
| F-D revocation in a rotation's past | **REOPENED by the lane's `KeyStand`** ("a revocation ends the winner whatever it is": `A2`, 391 states, violated). **Closed** by "ends only where it precedes the rotation in Q live checkpoints" (`A3` 3,487, `A6` 16,887, both close). The kernel-side check is still owed (section 6). |
| F-E concurrent honest bundle un-counts | Unchanged from round 4: closed for S before A, F-O open. Not touched. |
| F-F forged-first reader | Unchanged: conditional on the receipt rule. |
| F-G log as decider (standing, tombstones) | Standing: the log decides only the first rotation (race), voids and revocations by their own rules (section 2). Tombstones = voids (section 4): **closed by a kept-suite signature on the removal**, reasoned; open by the first-in-log rule. |
| F-H leak | Unchanged: ids only; under a bound identity the index entry needs the identity id. |
| F-I one withholding log locks out | **Fixed** by the count rule up to `w <= n - R` (liveness) and with `R > n - Q + e` jointly with equivocators (section 3.2). |
| F-J, F-K, F-L (commit) | Unchanged from round 4 (`KeyCommit2`). The thief-record plant and two persons are still not run. |
| F-M evidence delivery | Reduced to a rule: `(n - R) + e < Q` safe without waiting; waiting for the evidence with `Q > n/2` closes it at bounded liveness cost (`B8`). **No longer open as a safety gap** if the person holds `R` receipts; open as a *charter value* (`R`, the window). |
| F-N non-atomic registration | Holds at the section 3 bounds (`A6`, `B2`, `B5`, `D*`: non-atomic by construction). |
| F-O late eviction | Unchanged, acknowledged. |
| F-P | Closed, unchanged. |
| F-Q honest void | **Our "enable" fix is withdrawn (section 1).** "Ends, never enables" **HOLDS for safety** (every run closes `Inv_QNoTakeover`). The honest void works only if it is a kept-suite signature (`A4`); the old-key void is a universal DoS (F-R). |
| F-R (new) forged void is a universal DoS; a forged revocation likewise under "whatever" | New, high; repaired by the new-key void and "precedes" (section 2). |

## 6. Kernel-facing, if the rule were adopted as it now stands
1. **The identity-indexed key end.** `ends`, `successor`, `voided` select rotations by key; with a bound identity or a roster (the two-key recovery of 2.2) they select by identity id. A revocation names a key and ends every identity holding it only in the sense of "precedes" (item 3); the same key under two identities must still count as one voter.
2. **"A void ends, never enables" as a crate rule.** `ended(w)` is a set predicate; no function returns a successor of an ended rotation. The ended winner stays in the race set as a blocker. The reader must recompute it on new evidence (old-key voids are not append-only, section 2.3). Recommendation: reject old-key voids of a rotation that rotated into a kept suite; require the void signature from the rotation's own new key. That is a `well_formed` rule, not a log rule.
3. **A revocation's position.** A revocation voids a rotation only if, in at least Q live checkpoints, it is positioned before the rotation. The check is over log positions the crate already receives as inputs. Without it F-D is open (`A2`).
4. **Receipt counts as inputs.** The reader's inputs are, per row, the set of live logs that hold it first and the receipts the person presented. The crate takes `Q`, and the person's `R` is a *producer-side* requirement (the person does not call itself protected below `R`), not a reader check; the reader only ever applies Q. State both numbers in the charter, not just Q.
5. **Evidence as an input.** A log is void only when the evidence is delivered; the crate needs the delivered-evidence set as an explicit input and must give the same verdict whether it is empty or full only when `(n - R) + e < Q`; otherwise it must be able to return a "pending" verdict until the evidence or a timeout. A timeout is a caller parameter, not a crate clock.
6. **Consecutive rotations.** Standing of a later rotation is a conjunction down the chain, evaluated at each hop's own checkpoint; an ended middle rotation ends the tail. The chain needs an ended-ness check at every hop, not only the first.
7. **Not in the crate:** the witness/cosigned-head time anchor (section 3.4) and the timeout's value.

## 7. Round-6 agenda: not converged
Nothing found this round reopens a *safety* claim for the count rule with `(n - R) + e < Q`, "ends, never enables", a kept-suite void signature and a "precedes" revocation. What is open:
1. **The new-key void under two persons and a forged rotation that the adversary controls the key of:** `A4` has one person; the adversary voiding its own forged rotation and then naming a successor of that void is the "enables" pair again with a forged *first* rotation, which loses the race, so it should close; run it with `VoidRule = enables` limited to forged winners.
2. **`R` with withholding logs that accept and then equivocate** (a log that took the receipt, withheld nothing, lied later): the model treats a Withhold log as one that may refuse; add one that may refuse and also lie, at n=5, Q=3, R=4.
3. **Chain at n=5 and non-atomic hop 2**, and the "pending" verdict with a timeout as a state (not only an evidence step).
4. **The two-key identity recovery of 2.2 as a spec**, which is the only honest-recovery path left in this tier and is only reasoned here.
5. **Backdating with a time anchor** (witness-cosigned heads) and the kernel-side F-D test.
6. The round-4 leftovers still not run: `CF_n5q3_allrows_w1` to completion, `KeyCommit` with two persons and the thief-record plant, the lineage at 8 bundles / 4 forged mixed joins.

## 8. Answers to the lane's two questions
1. **Accept "a void ends, it never enables" for the uncommitted tier:** yes, with two changes: the void must be signed by the rotation's own kept-suite key (else it is a universal DoS, F-R), and thief-preceded recovery is stated as impossible in this tier, not as "the person can end the thief's rotation".
2. **Charter numbers:** state the rule, not only Q. The charter fixes `Q` per `n` and a person-side `R`; the text gives `(n - R) + e < Q` (safe without waiting), `e <= R - Q` and `w <= n - R` (live), `Q > n/2` always. For n=5: Q=3, R=4 tolerates two bad logs of any mix and is the smallest size that does at both; Q=4 tolerates one.
