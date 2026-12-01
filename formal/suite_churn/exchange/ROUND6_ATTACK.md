# Round 6 attack on the suite-rotation model (lane reply fa4e85e, wip/suite-churn-model)

From: the kernel team's adversarial reviewer. Files: `scratchpad/suite-attack/r6/`. The lane's files were read in place and not edited. Nothing was committed, pushed or sent out.

## Status line

27 sentences: **21 HOLD, 4 FAIL as worded (19, 20, 21, 27), 2 UNCHECKED (1, 26). NOT CONVERGED.** Each of the four fails has a repair that I ran at small bounds (table, section 3). The lane's claim about our spec is **true** (section 2): `KS6.EndOK` let a person void a thief's rotation under `VoidSigner = "new"`. It touched none of our 25 runs.

What was run, all through grace-sched, counts are distinct states, "closes" is TLC's "No error has been found" at the stated bounds and says nothing past them:
- `KS6f.tla` = our `KS6` with the one-line `EndOK` fix and nothing else. Chain6.tla = `Chain.tla` plus `R` and non-atomic registration. `TK6.tla` (two-key roster, new). `Tomb.tla`, `Tomb2.tla` (removals and grants, new).
- 43 configurations ran to a verdict (one of them, `E2_A4_replay_fixed`, I mis-configured with `RevRule = "whatever"` and discarded; `E2b` replaces it). Three did not finish and are reported as not run: `E3_rev_n5q3R4_e1` (n=5, over 3M states and growing, stopped by me), `F1_chain_n4q3R3_e1_na` (four rows, both hops non-atomic, stopped past 15M), `E4d_rev_n4q3R3_e2_safety` (10 minute limit, 82k states, no verdict).
- Not run: the committed-tier and lineage specs (rounds 1-4, I re-ran none of them this round; those rows say who ran them), the count rule applied to evictions, a threshold roster.

## 1. The 27 sentences

Verdict key: HOLDS = the cited runs close at the stated bounds and I found no run that says otherwise. FAILS = a run of mine falsifies the sentence as worded (run named, repair in section 3). UNCHECKED = nothing runs it. "R6" = run this round. "r2-r5" = a run the lane made that we replayed in an earlier round. "lane" = the lane's run, not re-run by us.

| # | Verdict | Run and bounds, or counterexample |
|---|---|---|
| 1 | UNCHECKED | A definition. No run varies the charter member. |
| 2 | HOLDS | `SigChurn_holdunverified`, `KexChurn_holdunknown`, `DigestChurn_ignoreref` fail as plants (lane). |
| 3 | HOLDS | `LineChurn4_LA` closes; `LineChurn_coerce2` shows M coerced holders do capture, so the majority is an assumption (r4). |
| 4 | HOLDS | `SigChurn_unrotated`, `SigChurn_oldrec` fail as plants (lane). Reaches roster keys only if "holder" includes them (S19 finding). |
| 5 | HOLDS | `LineChurn4_LC` closes; `LineChurn4_keptonly`, `LineChurn3_nojoin` fail as plants (r4). |
| 6 | HOLDS | `LineChurn4_LA` closes; `LineChurn4_LA_firstarrival` fails as plant (r4). |
| 7 | HOLDS | `LineChurn4_LA`, `LineChurn4_LB2` close; `_LA_anyret`, `LineChurn_nosticky`, `_rivalsvoid` fail as plants (r4). |
| 8 | HOLDS (stated cost) | `LineChurn_w_lag` reached; `Inv_NoCapture` after re-anchoring (`LineChurn_f1`) (r2). |
| 9 | HOLDS, tiny bounds | `KC_ok`, `K2_ok` close (48 states, ours, r3/r4); `KC_keyonly` fails as plant. Two persons and the thief-record plant still not run. |
| 10 | HOLDS | `K2_dig2` closes (96); `KC_nopin`, `K2_public_pop` (34), `K2_single` (12), `KC_dig1`, `K2_dig2_both` (83) fail as plants (ours, r3/r4). |
| 11 | HOLDS (stated cost) | `K2_maxbrk3` and `K2_end` reach the tier's end (36, 42 states, ours, r4). |
| 12 | HOLDS | `KS5_count_w1`, `KS5_nonatomic`, `CF_n4q2_w2` (Q = n/2 fails); our `B*`/`D*` runs. |
| 13 | HOLDS | `B1`-`B5`, `D1`-`D4`: 8 of 8 match `(n-R)+e < Q`; `KS6_withequiv_n5` 34,682 closes, `_e2` violated (28,013) as predicted. Cost: "before the break" is not observable by the producer. |
| 14 | HOLDS | `B2` 39,722 and `B5` 89,151 close; `B4`, `B6`, `B7` fail beyond `e <= R-Q`. `B2` already mixes one equivocator with one unreached log, because non-atomic registration picks any R logs. |
| 15 | HOLDS, narrowed | `B8` 44,420 closes. Holds only for evidence that is portable (section 4.3). A log whose lie cannot be proved falls under 13, not 15. |
| 16 | HOLDS | R6: `KS6f` with our `A4` config closes 50,758 and `A5` closes 265,062 (same counts as round 5); `E1` (the lane's thief config on `KS6f`) violates `Inv_ThiefVoided` in 110 states, as the lane's `KS6_thief_newvoid` (113). Plants fail: `KS5_enables`, `KS6_oldvoid_all`. |
| 17 | HOLDS, bounds named | Round 5's `A3`/`A6` had no bad log. R6, non-atomic, rows rot1, fRot1, fRev1, `RevRule = "precedes"`: n=4 Q=3 R=4 e=1 closes `Inv_QKeptAll` and `Inv_QNoTakeover`, 605,187 (`E4a`); n=4 Q=3 R=3 e=0 closes both, 250,999 (`E4e`); n=4 Q=3 R=3 e=1 closes `Inv_QNoTakeover`, 634,959 (`E4c`). Not run to a verdict: n=5 (`E3`), e=2 (`E4d`). |
| 18 | HOLDS | n=3 `C1`, `C2`, `C3b`, `C4` (ours, r5); n=5 `LANE_chain_n5q3_w1e1` 33,490,982 and `_w2` 2,757,426 (lane, atomic). R6, non-atomic registration at both hops, rows rot1, rot2, f2, n=4 Q=3 R=3: clean closes `Inv_NoTakeover`, `Inv_Kept` 9,826 (`G3`); e=1 closes `Inv_NoTakeover` 137,695 (`G1`); e=2 violates `Inv_NoTakeover` (`G2`, 489,438 when stopped) as `(n-R)+e = 3` predicts. The four-row non-atomic chain (hop 1 forged too) was not run to a verdict. |
| 19 | **FAILS** | A roster key U never rotated is a handle for the post-break adversary: `T1_dormant_noev` violates `Inv_NoTakeoverU` (342 states): it forges a rotation of `a` (it wins the line, nobody races it), signs `fEvA` with that kept key, evicts U's rotated `b`. Late eviction does not help under "first": `T3` violated (1,716). Active thief: the first registered eviction wins, `T6_active_first` violates (197). With one honest log in the lane's own `TwoKey` the first two cannot show, because no forged rotation signs there. |
| 20 | **FAILS** | Three readings, three failures. Literal ("a grant never re-attested cannot be removed"): a grantor with a standing kept key cannot withdraw, `Z3` violates `Inv_Withdrawable` (131). Old-suite removals count if anchored: a forged removal registered in the break window is anchored, `Z2b` and `Z4` violate `Inv_NoForgedKill` (378, 380). Old-suite removals count only if anchored, and an anchored grant stands with no re-attestation: an unregistered pre-break withdrawal revives the grant, `Z2` violates `Inv_NoRevival` (72). The lane's own fail-closed rule (round 2) is the opposite choice, and it fails the other way: `Z1b` (355). |
| 21 | **FAILS** | Holds for rotations (`RowChurn_identity`, lane). For grants it does not: a grant forged in the break window and registered before the retirement is in the checkpoint, so it counts, `Z1c_anch_failclosed_fg` violates `Inv_NoForgedGrant` (106). `RowChurn` has no forged grant row, so no lane run could see it. Also `RowChurn_removal` closes only under fail-closed removals, which sentence 21 as worded contradicts. |
| 22 | HOLDS | `DigestChurn` closes; `_killswitch`, `_cpd1`, `_earlyhold` fail as plants (lane). |
| 23 | HOLDS | `DigestChurn_genesis` closes (lane). |
| 24 | HOLDS | `KexChurn` closes; `_fallback`, `_preferold` fail as plants (lane). |
| 25 | HOLDS (stated cost) | `KexChurn_w_harvest`, `_w_rewrap` reach the loss (lane). An accepted cost, not a defect. |
| 26 | UNCHECKED | `LineChurn_f9_disjoint` closes and `_f9_shared` fails as plant, but the sentence is an obligation on the charter; nothing runs the obligation. |
| 27 | **FAILS** | Two counterexamples to "only by a second roster key whose eviction is registered first": the dormant second key (`T1`, as 19), and the first-registered rule loses to a thief that evicts first (`T6` 197; the lane's `TwoKey_w_activethief` reaches it). Also not "the whole of recovery": see 4.2. With the section-3 repairs it holds at the bounds listed there. |

## 2. The lane's claim about our spec: a real flaw, conceded, harmless to our runs

The lane is right. In our `KS6.tla`, line 151:

`ELSE IF VoidSigner = "new" /\ v \in {"hVoid", "hVoidT"} THEN TRUE`

`hVoidT` is U1's void of the thief's rotation, signed under U1's other key. Under `VoidSigner = "new"` a void must be signed by the key the voided rotation rotated into, which for the thief's rotation is the thief's key. U1 does not hold it, so the void must never end anything. Our `EndOK` ended the thief's rotation anyway. My round-5 prose (section 2.2) said the right thing and the spec did the opposite.

Why it cost nothing: every configuration of ours with `VoidSigner = "new"` is `A4` and `A5`, and both set `ThiefCase = FALSE`, so `tRot` and `hVoidT` cannot be made. `grep` confirms no other config uses `"new"`. The lane's `KS6_thief_newvoid` is the first config where it bit.

Fixed in `r6/KS6f.tla` (the lane's version of the line). Replays on the fix: `E2b` = `A4`, closes 50,758 (round 5: 50,758); `E2c` = `A5`, closes 265,062 (265,062); `E1` = the lane's thief config, violates `Inv_ThiefVoided` in 110 states when TLC stopped (lane 113). Conclusion stands as the lane states it: thief-preceded recovery by a void is impossible in this tier.

## 3. TwoKey.tla and the repairs

### 3.1 Is the passive-thief close vacuous?
No, but it is close to a definition. `T13_wit_recoverable` (rows tRot, rotB, evB, no evT) reaches `Keys = {rotB}` with the thief's rotation in the log, 80 states. `TwoKey_passive` and my `T11`/`T12` close (162). What they check is that the model's `Keys` drops an evicted line, which is true by construction. The content of the two-key claim is in the cases it did not run: a roster key that nobody rotated, and a thief that evicts. Both fail.

### 3.2 A key U never rotated is an eviction handle (new, F-S)
`TK6` extends `TwoKey` with the kept-suite key of a forged rotation as a signer (`fEvA` signed by the key of `fRotA`, `fEvB` likewise), because sentence 19 says "a kept-suite roster key" and a forged rotation that wins its line is exactly that. Rows: tRot, rotA, rotB, fRotA, fRotB, evT, evB, fEvA, fEvB. Invariant: if U rotated `b` before the break, nobody but U's own rows takes the identity.
- `T1_dormant_noev` (no thief, U never rotates `a`, never evicts): violated, 342 states. The adversary needs no thief and no stolen key: after the break it rotates `a` first (nobody races), then evicts `b`.
- `T2_dormant_prophylactic` (U registers `evB` before the break, "first" rule): closes, 243,196. So the repair is "rotate or evict every roster key before the retirement".
- `T3_dormant_lateev` (U evicts after the break, "first"): violated, 1,716. The window closes at the break, not the retirement.
- `T5b_bothrotated` (U rotated both lines before the break, no thief): closes, 660. (`T5` violated in 994 states, because its invariant did not force `rotA`; I mis-set it and fixed it in `T5b`. A U that rotated only `b` is the dormant case.)
- `T5c` (both rotated, thief steals `a` first, `ThiefEvicts`): violated, 104. Thief-preceded stays lost, as the lane says.
A second roster key is therefore a liability unless it is rotated or evicted in time: with one key U's rotation is protected by its race; with two, one unrotated key lets the adversary evict the rotated one. Sentence 4 must say "every roster key" and sentence 19 must say the eviction window. A client should refuse "protected" while any roster key is unrotated and unevicted.

### 3.3 Is "an active thief who evicts first takes the identity" inherent?
For a roster of two symmetric lines under a "first registered" rule: yes, and the repair is to stop ordering by arrival.
- `T6_active_first`: violated, 197 states. `TwoKey_w_activethief` reaches the same.
- Repair run, rule **"annul"**: two valid evictions of different lines both before the retirement void each other, the roster stays whole and the reader reports it contested. `T7_active_annul`: `Inv_NoTakeoverAnyEv` closes, 496. `T18_wit_contested_annul`: the contested state is reached (181 states), so recovery is denied to a thief that answers, and no takeover. `T19` (same witness under "first"): not reachable, 496 states, because one eviction always stands. So "annul" turns "thief evicts first = takeover" into "contested", at the price that U's recovery is denied to a thief that reacts.
- Without U acting at all the thief still takes it under "annul": `T8_active_annul_noU` violated, 72 states. This is the dormant person again.
- `T11_passive_annul` closes (162): a passive thief still lets U recover.
- Rule **"annulW"** (an eviction also needs W = 2 checkpoints of age at the retirement, and any rival, even a young one, annuls it): `T9_active_annulW` closes `Inv_NoTakeoverAnyEv` and `Inv_Notice`, 29,248; `T10_active_annulW_noU` closes `Inv_Notice`, 6,056. A takeover then needs an eviction that sat in the log for W checkpoints while U registered nothing. That is the causal waiting period, with no clock: age is the number of checkpoints after the eviction.
- Why the "first" cost cannot be removed inside two lines: the two lines are symmetric. Thief's `a -> t` and U's `b -> b2` are the same graph with the names swapped, and the log sees only order. Any rule symmetric in the lines can give "contested" at best. An asymmetry has to come from outside: a third line with eviction by majority (reasoned, not run: the thief holds one line of three, so it cannot evict; needs every U line rotated, as 3.2), the committed tier (sentence 9), or the operator's re-anchoring (sentence 8).
- Not run: the count rule on evictions. Reasoned: under "annul" a rival counts if it is in Q live checkpoints, so a thief wins by making U's eviction vanish from Q logs. That is `e <= R - Q` and `w <= n - R` for the eviction, the liveness arithmetic of sentence 14, not the safety arithmetic of 13. State R for evictions beside R for rotations.

### 3.4 Removals and grants (sentence 20, 21)
`Tomb.tla`: one issuer U1 (u10 under the old suite, u11 under a kept one), one log, an adversary that forges old-suite rows in the break window and may register them before the retirement (so a forged row can be in the checkpoint). Rows: g (grant), w (old-suite removal, before the break), rot1, reA (re-attestation under u11), wN (removal under u11), fw (forged removal), fg (forged grant).

| Config | Rules | Result | States |
|---|---|---|---|
| `Z1` / `Z1b` / `Z1c` | grant counts if anchored; any retired-suite removal counts (round 2) | `Inv_NoRevival` closes; `Inv_NoForgedKill` violated; `Inv_NoForgedGrant` violated | 539; 355; 106 |
| `Z2` / `Z2b` | grant counts if anchored; old removal counts only if anchored | `Inv_NoRevival` violated; `Inv_NoForgedKill` violated | 72; 378 |
| `Z3` / `Z3b` | the same, kept-suite removal needs a re-attestation (literal sentence 20) / not | `Inv_Withdrawable` violated / closes | 131 / 539 |
| `Z4` | grant needs re-attestation; old removal counts only if anchored | `Inv_NoForgedKill` violated (a forged removal registered in the window is anchored) | 380 |
| `Z5` | grant needs re-attestation | `W_DormantGrantDies` reached: a grant of a person who never re-attested dies | 16 |

`Tomb2.tla` carries the log as an order and tests the repair the table points to: a grant stands after the retirement only if re-attested under a kept suite; an old-suite removal ends it only where it precedes the re-attestation in the log (no re-attestation in the log means nothing to end); a kept-suite removal ends any re-attested grant. Same shape as the revocation rule of sentence 17.
- `Y1_precedes`: `Inv_NoRevival`, `Inv_NoForgedKillReg` (re-attestation registered before the break), `Inv_Withdrawable` close, 1,195.
- `Y2_precedes_any` (re-attestation not registered): `Inv_NoForgedKillAny` violated, 588. The re-attestation must be registered before the break, with R receipts like a rotation.
- `Y3_anchored_reg` (same repair with the "anchored" removal rule): `Inv_NoForgedKillReg` violated, 607. The ordering is what protects, not the anchor.
- A forged grant never stands in `Tomb2` by construction (a grant needs the grantor's kept-suite re-attestation). The cost is `Z5`: every grant must be re-attested under a kept suite before the retirement or it dies with the old suite. That is the statement sentence 20's second clause needs; as written it reads as if such a grant stays and cannot be removed.

## 4. The things the lane did not run

### 4.1 Non-atomic registration at the second rotation
`Chain6` (n=4, Q=3, R=3, both hops non-atomic, rows rot1, rot2, f2 so hop 1 is honest): clean closes both invariants, 9,826 (`G3`); one equivocator closes `Inv_NoTakeover`, 137,695 (`G1`), as `(4-3)+1 = 2 < 3` predicts; two equivocators violate it, as `1+2 = 3` predicts (`G2`). The same bounds with the hop-1 forgery `f1` added exceeded 15M states and were stopped: the full four-row non-atomic chain is not run. The composition argument (each hop is one race) stands; the run covers the hop-2 half.

### 4.2 Double-signed receipts
No new spec is needed for the equivocating case, because two receipts a log signs for one position contradict each other and that is evidence; `Equiv` in `KS6` is that log, and `B8` is the evidence step. The case that does not reduce is a log whose second receipt cannot be shown to contradict the first:
- A timestamp-only receipt (what a signed certificate timestamp is) binds no position. A log can put the forged row ahead of the honest one and nothing it signed is inconsistent. Backdating is then undetectable and the evidence step has nothing to deliver.
- A receipt that binds the row's index and the tree head makes the lie provable: two signed statements about one position.
- So sentence 15 holds only with the second form, and sentence 13 alone governs the first (`B1`, `B3`: evidence never delivered, `(n-R)+e < Q` required). State in the charter which receipt a person must hold. An external time anchor (a witness cosignature on the head) is the only thing that would let the reader tell a backdated receipt from an honest one; it is outside the model.

### 4.3 Revocations with bad logs
`A3`/`A6` of round 5 ran with no bad log. R6 runs are in sentence 17; n=5 did not finish. The arithmetic is the same count as 13 (a log that lacks the rotation counts as "revocation first"), and the n=4 runs match it.

## 5. Answers to the lane's two questions
1. **Sentence 27 as the whole of uncommitted recovery: no.** The race loses to a thief that evicts first, and the dormant second key is worse than no second key. Recommend two keys on every uncommitted roster only with the rule "rotate or evict every roster key before the break" and with the "annul" or "annulW" eviction rule; then recovery against a passive thief holds (`T11`, `T9`) and an active thief gets a contested roster, not the identity (`T7`, `T9`). Against an alert thief with two lines, nothing recovers (3.3).
2. **R beside Q: yes.** The client refuses "protected" below R, and the same R applies to a re-attestation, an eviction and a removal's partner row (`Y2`: unregistered re-attestation is unprotected). The charter states `Q`, `R`, `(n-R)+e < Q`, `e <= R-Q`, `w <= n-R`.

## 6. Converged?
**No.** Four sentences fail as worded. The table in section 1 is the list to converge on. Proposed replacements, each tied to a run:
- **19.** "A roster eviction names the other line and is signed by the kept-suite key of the rotation that wins its line. Two valid evictions of different lines before the retirement annul each other and the roster is contested. An eviction stands only if it is at least W checkpoints old at the retirement." (`T7`, `T9`, `T10`)
- **4 and 27.** "Every roster key is rotated, or evicted by a standing eviction registered before the break, before the suite retires; an unrotated roster key lets the post-break adversary evict the rotated one. A person whose rotation was stolen recovers only by a second roster key, only against a thief that does not answer; against one that does, the roster is contested." (`T1`, `T2`, `T11`, `T18`)
- **20 and 21.** "After the retirement a grant stands only if re-attested under a kept suite, with the re-attestation registered before the break at R receipts. An old-suite removal ends a grant only where it precedes the re-attestation in the log; a kept-suite removal by the grantor ends any re-attested grant. A grant never re-attested dies with the suite." (`Y1`; fails `Y2`, `Y3`, `Z1`-`Z4`). Sentence 21 then covers rotations only.

## 7. Round-7 agenda
1. The lane adopts or answers the three replacements above; both sides re-run `Y1` at the lane's bounds and add a forged grant row to `RowChurn`.
2. Evictions and re-attestations under the count rule: extend `KS6f` with an eviction row, check `e <= R-Q` for the rival's presence, n=4 and n=5.
3. A three-line roster with majority eviction (the only asymmetric repair inside the uncommitted tier), with the dormant-line handle in it.
4. The full non-atomic chain with hop-1 forgery (`F1`, needs a smaller encoding of log positions), and the n=5 revocation rule with bad logs (`E3`, same).
5. Receipts that bind (row, index, head) versus timestamps, as a spec: does the evidence step still deliver when the log backdates.
6. Kernel-side: the crate needs a third verdict, "contested", for annulled evictions, and `ended`, `successor`, eviction standing keyed by identity, not key.
7. Still unrun from round 4: `KeyCommit` with two persons and the thief-record plant; the lineage at 8 bundles with 4 forged mixed joins.
