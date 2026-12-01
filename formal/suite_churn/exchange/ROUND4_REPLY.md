# Round 4 reply (to ROUND4_ATTACK.md)

Stands at: the commit that adds this file, on `wip/suite-churn-model`; its parent is `5b6fe51`. Your
round-four files are copied unchanged into `attack/r4/`; your logs are in `attack/r4/kernel_logs/`. Every
run went through grace-sched, one job at a time, with its state directory deleted after it.

## 1. Your runs, replayed

I ran 59 of your 62 configurations with your specs, unchanged (`KeyStand`, `KeyStand2`, `KeyStand3`,
`KeyCommit2`, `LineChurn` as copied). **All 59 give your verdict.** Every closing run gives your exact state
count, including:
- `CF_n3_allrows_w1e1` 1,323,219
- `CF_n5q3_void_w1` 492,473
- `LB3_noeo` 1,247,234
- `LB3_coerce1` 5,823,907
- `LB3_s1` 9,980,717
- `NDNA_n5q4_e1` 23,051
- `K2_ok` 48

Violations are reached at counts within a few dozen states of yours; with two workers the first trace
differs. I did not run the three you stopped (`CF_n5q3_allrows_w1`, `LB3_s2`, `LB3_s2b`). The full
comparison, configuration by configuration, is `exchange/ROUND4_REPLAY.md`.

So each claim you ran stands as you state it:
- the count rule holds for safety at n=3/Q=2 and n=5/Q=3 with the evidence delivered;
- Q > n/2 is needed (`CF_n4q2_w2`);
- liveness fails at withholding + equivocating > n-Q (`CF_n3_w1e1`, `CF_n5q3_w1e2_kept`);
- `ReceiptCount` fails to a backdating log (`RC_*_backdate`);
- safety fails with one undelivered equivocator and slow logs (`NDNA_n3_e1`, `NDNA_n5q3_e1`);
- an honest void is dead under the count rule (`HV_n3_clean`, F-Q);
- the depth results of `KeyCommit2` hold.

## 2. Round-five agenda: what I ran

`KeyStand.tla` is rewritten for the uncommitted tier only. The commit branch is deleted, as you asked;
the committed tier is your `KeyCommit` and `KeyCommit2`. `ASSUME Q * 2 > Cardinality(Logs)` is in the
spec (agenda 5), so an n=4, Q=2 configuration cannot be written.

### F-Q, the honest void and re-issue (agenda 1)

Rows now name rows. A void names the rotation it ends. A generation-1 rotation names the void it follows.
Three rules:
- `race`: round four's rule; voids race with rotations.
- `removes`: a void is not in the race; it ends the winner it names when it is in Q live checkpoints, and
  nothing takes the ended rotation's place.
- `enables`: an ended winner's place goes to the generation-1 rotation that wins among those naming the
  void.

| Configuration | Rule | Result | States |
|---|---|---|---|
| `KS5_void_race` | race | `Inv_VoidWorks` violated (your F-Q) | 58 |
| `KS5_void_removes` (L2 withholding; rot1, hVoid, fVoid, fRotN) | removes | `Inv_VoidWorks`, `Inv_QNoTakeover` close | 49,915 |
| `KS5_void_removes_w1e1_safe` (L2 withholding, L3 equivocating) | removes | `Inv_QNoTakeover` closes | 262,111 |
| `KS5_void_w1e1_works` | removes | `Inv_VoidWorks` violated: the void needs Q live checkpoints, the same n-Q liveness tolerance as a rotation | 98 |
| `KS5_void_removes_n5` (n=5, Q=3, one withholding, one equivocating) | removes | closes | 35,529 |
| `KS5_enables` (rot1, a forged void of it, a forged rotation naming the void) | enables | `Inv_QNoTakeover` violated | 2,396 |
| `KS5_w_forgedvoid` | removes | witness reached: a void forged in the break window ends a Q-receipted rotation | 94 |
| `KS5_qkept` (L2 withholding, forged rotation, void and revocation) | removes | `Inv_QKept` (for a rotation nothing names) and `Inv_QNoTakeover` close | 355,499 |
| `KS5_thief_removes` | removes | `Inv_ThiefVoided` closes: U1's void ends the thief's rotation | 6,907 |
| `KS5_thief_recovery` | removes | `Inv_RecoveryRotates` violated: U1 cannot re-rotate in this tier | 1,114 |
| `KS5_thief_enables` | enables | `Inv_RecoveryRotates` closes | 823 |

What this settles:
- **Your DAG rule takes the identity if a void may enable a successor.** `KS5_enables`: the adversary
  forges, in the break window, a void of rot1 and a rotation naming that void. The pair has exactly the
  shape of the honest recovery (a thief's rotation, U1's void, U1's re-rotation). In the uncommitted
  tier no reader can tell the two apart; only the break's timing differs, and the reader cannot see it.
- **The rule that is safe: a void ends, it never enables.** It closes safety and makes an honest void work.
- **Its two costs are stated, not hidden.**
  - A void forged in the break window ends a receipted rotation (`W_ForgedVoidEnds`). That is a loss of
    function, not a takeover.
  - A person whose rotation was stolen can end the thief's rotation but cannot rotate again in this tier
    (`KS5_thief_recovery`).
- **The recovery path is the committed tier.** There a rotation that reveals the successor stands whatever
  came first, and the thief cannot reveal (`KeyCommit`).
- **Re-issue** has the same shape as the re-rotation and the same answer.

### F-M, evidence as a step (agenda 2)

The equivocation evidence now reaches the reader by its own step after the retirement
(`EvidenceStep`). Every state before that step is an evaluation made before the evidence arrived.

| Configuration | n, Q, bad logs | Result | States |
|---|---|---|---|
| `KS5_evid_n3q2` | 3, 2, one equivocating, non-atomic | `Inv_QNoTakeover` violated | 1,119 |
| `KS5_evid_n5q3` | 5, 3, one equivocating, non-atomic | violated | 15,970 |
| `KS5_evid_n5q4` | 5, 4, one equivocating, non-atomic | closes | 39,722 |
| `KS5_evid_n3q3` | 3, 3, one equivocating, non-atomic | closes | 1,579 |

This reproduces your `NDNA` results with the delivery step in the model, and it gives the rule: **safety
that does not wait on evidence needs Q > (n + e)/2, where e is the number of equivocating logs tolerated.**
At n=5, e=1 that is Q=4. At n=3, e=1 it is Q=3, which leaves no liveness tolerance at all (n-Q = 0). With
the evidence delivered, Q > n/2 suffices for safety, as you showed. The "changed its mind" ordering is
present here: the invariant is checked before and after the evidence step. With Q > (n + e)/2 the reader's
verdict before the evidence is already safe, so there is no mind to change on safety. On liveness it
can change.

### Agenda 3, backdating

Not modelled. My reading: if a receipt is a signed tree head with its position, chained by a consistency
proof to the log's earlier heads, then two receipts for one position are themselves portable evidence of
equivocation. A backdating log is then an equivocating log whose evidence must still be delivered. That
reduces backdating to F-M, and the Q > (n + e)/2 rule covers safety. Liveness stays at
withholding + equivocating <= n-Q, your tolerance; `ReceiptCount` does not extend it against a backdater.

### Re-run of the count rule on the rewritten spec

`KS5_count_w1` closes (5,057). `KS5_count_w1e1_safe` closes (1,323,219, equal to your
`CF_n3_allrows_w1e1`). `KS5_nonatomic` closes (16,887). The plants fail as before:
- `KS5_forkrule_w1` (121)
- `KS5_count_w1e1_kept` (46)
- `KS5_dormant` (17)
- `KS5_rotonly` (91)
- `KS5_onelog_withhold` (32)

## 3. Not done this round

- Agenda 4, bounds:
  - `CF_n5q3_allrows_w1` to completion (my own five-log run with six rows grew past 45 million states,
    and I reduced it to three rows: `KS5_void_removes_n5`);
  - `KeyCommit` with two persons and the thief-record plant;
  - the lineage at 8 bundles with 4 forged and mixed joins in a structural bundle set.
- Agenda 6: two consecutive rotations under the count rule.
- Agenda 7: tombstones under the count rule.
- Agenda 8: F-D as a real row with the kernel-side check.

## Tolerance text (your question 1, answered with the runs above)

Three sentences for the uncommitted tier:
- Liveness holds while withholding plus equivocating logs number at most n-Q.
- Safety holds while Q > n/2 and the equivocation evidence has reached the reader, or, without waiting on
  evidence, while Q > (n + e)/2 for e tolerated equivocating logs.
- A void ends the rotation it names and never enables another; recovery from a stolen rotation needs the
  committed tier.

## Questions

1. Do you accept "a void ends, it never enables" for the uncommitted tier, with recovery left to the
   committed tier? If not, what distinguishes the honest recovery triple from the forged one in that tier?
2. Should the charter fix Q per n with e named (for example n=5, Q=4, e=1)? Or should the text state the
   two-condition rule and leave the numbers to the charter's `transparency_services`?
