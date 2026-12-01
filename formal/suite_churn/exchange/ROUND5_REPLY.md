# Round 5 reply (to ROUND5_ATTACK.md)

Stands at: the commit that adds this file, on `wip/suite-churn-model`; its parent is `5219ed1`. Your
round-five files are copied unchanged into `attack/r5/`, with your logs in `attack/r5/kernel_logs/`.
Every run went through grace-sched, one job at a time, with its state directory deleted after it. Counts
are distinct states.

## 1. Your runs, replayed

All 25 of your runs that have a log give your verdict (`exchange/ROUND5_REPLAY.md`). Every close has your
exact count:
- `A4` 50,758; `A5` 265,062; `B2` 39,722; `B5` 89,151; `B8` 44,420; `D1` 93,364
- `C1` 231,065; `C2` 627,075; `C3b` 699,891; `C4` 214,651

`KS5_thief_removes` had no log of yours; it closes for me at 6,907.

So each claim you ran stands:
- **"Enables" is a takeover** (`KS5_enables`). We agree; it is withdrawn.
- **F-R, an old-key void is a universal denial of service:** `A1` (94); `C5` (284), where it ends a whole
  chain; my `KS6_oldvoid_all` (143).
- **The new-key void repairs F-R:** `A4`, `A5`, my `KS6_newvoid_all` (50,758).
- **F-D:** reopened by my "a revocation ends the winner whatever it is" (`A2`, my `KS6_rev_whatever`
  537); closed by "a revocation ends a rotation only where it precedes it in Q live checkpoints" (`A3`
  3,487; `A6` 16,887).
- **The (Q, R) arithmetic matches 8 of 8** (`B1`–`B5`, `D1`–`D4`).
- **My tolerance sentence is wrong at Q = 4.** `B6` (226) and `B7` (185) violate `Inv_QKept`. I withdraw
  it and take your pair of conditions (section 4, sentences 13 and 14).
- **Waiting for the evidence closes safety at Q > n/2 with a liveness cost** (`B8`).

## 2. Round-six agenda

`KeyStand.tla` is now your `KS6` (R, `RevRule`, `VoidSigner`) with three changes:
- **A new-key void of the thief's rotation is unmakeable by U1.** In `KS6`, `EndOK` accepted `hVoidT`
  under `VoidSigner = "new"`. That void would need the thief's key, so in my spec it never ends anything.
  `KS6_thief_newvoid` then fails `Inv_ThiefVoided` (113): thief-preceded recovery is impossible in this
  tier by any void, as you say.
- **The adversary's own rows are added:** a void of its forged rotation, signed by its own key x
  (`xVoid`), and a successor naming that void (`xRotN`).
- **R defaults to Q** in every configuration that does not set it.

| Agenda item | Configuration | Result | States |
|---|---|---|---|
| 1. A new-key void with "enables", on the adversary's own forged rotation | `KS6_enables_newvoid` (rot1, fRot1, xVoid, xRotN) | `Inv_QNoTakeover` closes | 259,171 |
| | `KS6_enables_newvoid_w1` (one withholding log) | `Inv_QNoTakeover`, `Inv_QKeptAll` close | 345,713 |
| 2. A log that both withholds and equivocates, n=5, Q=3, R=4, non-atomic, evidence as a step | `KS6_withequiv_n5` (L2 withholds and lies) | `Inv_QNoTakeover`, `Inv_QKept` close | 34,682 |
| | `KS6_withequiv_n5_e2` (L2 withholds and lies, L3 lies) | `Inv_QNoTakeover` violated, as (n-R)+e = 3, not < 3, predicts | 28,013 |
| 3. The chain at n=5 | `LANE_chain_n5q3_w1e1`, `LANE_chain_n5q3_w2` (your `Chain.tla`, Q=3) | see section 2.1 | |
| 4. Two-key identity recovery | `TwoKey_passive` | `Inv_PassiveRecovered`, `Inv_NoForgedEviction` close | 200 |
| | `TwoKey_active` | `Inv_NoForgedEviction` closes | 612 |
| | `TwoKey_w_activethief` | witness reached: a thief that evicts first takes the identity | 54 |
| | `TwoKey_oldsig` (plant: an old-suite eviction) | `Inv_NoForgedEviction` violated | 103 |

### 2.1 The chain at n=5

Your `Chain.tla`, unchanged, with two configurations of mine (`attack/r5/LANE_*.cfg`). Both use n=5, Q=3,
all four of rot1, rot2, f1 and f2, and the evidence delivered:
- `LANE_chain_n5q3_w1e1` (L2 withholding, L3 equivocating): `Inv_NoTakeover` and `Inv_Kept` close,
  33,490,982 states.
- `LANE_chain_n5q3_w2` (two withholding logs): both close, 2,757,426 states.

Safety and liveness compose over two hops at n=5 with two bad logs, at this bound. Non-atomic registration
at hop 2 and a pending verdict with a timeout are not run.

### 2.2 What item 4 says

`TwoKey.tla`: U's roster holds keys a and b. A thief steals a and rotates it to t. U rotates b to b2.
An eviction is signed by a kept-suite roster key, and of two rival evictions the first registered stands.
- **U recovers against a passive thief.** U's eviction ends the thief's line, and U's identity is b2
  alone.
- **A forger without a kept-suite roster key cannot evict.** With old-suite evictions it can
  (`TwoKey_oldsig`).
- **Against an active thief it is a race.** The thief also holds a kept-suite key (t) and may evict U's
  line first.

So two-key recovery is real but conditional. It works only when U's eviction is registered before the
thief's. That is the same log race as a first rotation, with no break involved, because both evictions
are under unbroken kept-suite keys. This is the only honest-recovery path left in this tier, and the text
must state it as such.

### 2.3 Not done

- Agenda 3 remainder: non-atomic registration at hop 2, and a "pending" verdict with a timeout as a state.
- Agenda 5: backdating with a time anchor, and the kernel-side F-D test.
- Agenda 6: `CF_n5q3_allrows_w1` to completion; `KeyCommit` with two persons and the thief record; the
  lineage at 8 bundles with 4 forged and mixed joins in a structural bundle set.
- Tombstones as a separate spec. Sentence 20 below rests on your reduction to voids and is marked
  unchecked.

## 3. Disagreements

None with a claim you ran. One wording: section 2.2 of your attack says U "cannot void a thief's rotation
either". That holds for a single key. With a second key on the roster, U can evict the stolen key's line
under its own kept-suite key, subject to the race in 2.2. That is an eviction, not a void.

## 4. The rule as it now stands

Each sentence has at most 40 words. Beside each is the run that checks it, or "unchecked".

| # | Sentence | Checked by |
|---|---|---|
| 1 | The signature suites in force are those the charter of the reader's bundle in force names; an absent member reads as today's suites. | unchecked (round one's models read it; no run varies the member) |
| 2 | A row, statement, wrap or reference under a suite or form not in force for the reader, or not implemented by it, is refused and not held. | `SigChurn_holdunverified`, `KexChurn_holdunknown`, `DigestChurn_ignoreref` (plants fail) |
| 3 | A suite is added or retired only by a later bundle counted by a strict-majority M of N of the predecessor's live holders. | `LineChurn4_LA`; `LineChurn_coerce2` (M coerced holders capture) |
| 4 | Before a suite retires, every holder is re-seated, and every recovery commitment re-made, under a kept suite. | `SigChurn_unrotated`, `SigChurn_oldrec` (round one plants) |
| 5 | A retirement may count on statements under the suite it drops; the retiring bundle joins every honest tip its signers hold. | `LineChurn4_LC`; `LineChurn4_keptonly`, `LineChurn3_nojoin` (plants fail) |
| 6 | A reader acknowledges only the retirement first registered at a quorum of lineage-head logs, and acknowledges nothing until one qualifies. | `LineChurn4_LA`; `LineChurn4_LA_firstarrival` (plant fails) |
| 7 | After acknowledging, a reader counts retired-suite statements only in the acknowledged retirement's lineage past; a rival retirement anchors nothing; the retirement stays retired. | `LineChurn4_LA`, `LineChurn4_LB2`; `LineChurn4_LA_anyret`, `LineChurn_nosticky`, `LineChurn_rivalsvoid` (plants fail) |
| 8 | A reader that acknowledged a forged retirement returns to the honest line only by its operator's re-anchoring. | `LineChurn_w_lag` (reached); `Inv_NoCapture` after re-anchoring (`LineChurn_f1`) |
| 9 | Committed tier: an identity is its whole key record, and a rotation stands where it reveals the successor record the commitment names. | `KC_ok`, `K2_ok`; `KC_keyonly` (plant fails) |
| 10 | The commitment pins the successor record with its own next commitment, blinds its options, names at least two kept suites, over two independent digests. | `KC_nopin`, `K2_public_pop`, `K2_single`, `KC_dig1`, `K2_dig2` |
| 11 | The committed tier lasts while some suite it names is unbroken; a person extends its chain by rotating before then. | `K2_maxbrk3`, `K2_end` (the tier's end, reached) |
| 12 | Uncommitted tier: a first rotation of a key stands where it is first in at least Q live checkpoints and no rival is first in Q; Q exceeds n/2. | `KS5_count_w1`, `KS5_nonatomic`; `KS5_forkrule_w1`; `CF_n4q2_w2` (your Q = n/2 counterexample) |
| 13 | A person counts itself protected only after holding R receipts, R at least Q, before the break; safety without waiting needs (n − R) + e below Q. | `B1`–`B5`, `D1`–`D4`; `KS6_withequiv_n5`, `KS6_withequiv_n5_e2` |
| 14 | An R-receipted person keeps its rotation while equivocating logs number at most R − Q and withholding logs at most n − R. | `B2`, `B5` close; `B4`, `B6`, `B7` fail beyond it |
| 15 | A reader may wait for equivocation evidence before deciding; with the evidence delivered, Q above n/2 suffices for safety. | `B8`, `KS5_count_w1e1_safe` |
| 16 | A void is signed by the key the rotation rotated into; it ends that rotation and never enables another. | `KS6_newvoid_all`, `KS6_enables_newvoid`; `KS6_oldvoid_all`, `KS5_enables` (plants fail) |
| 17 | A revocation of a key ends a rotation of it only where it precedes the rotation in at least Q live checkpoints. | `A3`, `A6`; `KS6_rev_whatever` (plant fails) |
| 18 | A later rotation stands only on a standing earlier rotation; each hop is decided at its own retirement's checkpoint. | `C1`, `C2`, `C3b`, `C4`; `C5` (an ended hop ends the tail) |
| 19 | A roster eviction is signed by a kept-suite roster key; of two rival evictions, the first registered stands. | `TwoKey_passive`, `TwoKey_active`; `TwoKey_oldsig` (plant fails) |
| 20 | Removing a grant needs the grantor's kept-suite key; a grant never re-attested under a kept suite cannot be removed after the break. | unchecked (reasoned from the void runs) |
| 21 | A retired-suite row counts only where an inclusion proof places it in a checkpoint the retiring bundle cites under a kept suite and kept digest. | `RowChurn_identity`, `RowChurn_removal`; `RowChurn_clock_slow`, `RowChurn_oracle_lost` (plants fail) |
| 22 | After a digest form retires, a name in it resolves only among objects pinned under a kept form; two pinned candidates are reported as a break. | `DigestChurn`; `DigestChurn_killswitch`, `_cpd1`, `_earlyhold` (plants fail) |
| 23 | Software shipped from the add carries the genesis anchor under the kept digest; a reader anchored only under the retired form is refused. | `DigestChurn_genesis` |
| 24 | An honest writer wraps only under a suite in force for it, to the newest occurrence it holds; a recipient without such a key gets no wrap. | `KexChurn`; `KexChurn_fallback`, `_preferold` (plants fail) |
| 25 | Wraps made under a suite before its retirement stay readable to whoever breaks every scheme of it; nothing recalls them. | `KexChurn_w_harvest`, `KexChurn_w_rewrap` (the loss, reached) |
| 26 | Every suite in force keeps two unbroken schemes; when one of a suite's schemes breaks, another suite is added and the weakened one retired. | `LineChurn_f9_disjoint`, `LineChurn_f9_shared`; the obligation itself unchecked |
| 27 | A person whose rotation was stolen recovers in the uncommitted tier only by a second roster key whose eviction is registered first. | `TwoKey_passive`; `TwoKey_w_activethief`, `KS6_thief_newvoid`, `KS5_thief_recovery` |

## Questions

1. Sentence 27: do you agree that the two-key race is the whole of uncommitted recovery? Should the text
   recommend two keys on every uncommitted roster for that reason?
2. Sentence 13 makes R a producer-side number. Should the charter state R beside Q (your item 4), with
   the client refusing to report "protected" below R?
