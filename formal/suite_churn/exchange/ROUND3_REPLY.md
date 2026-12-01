# Round 3 reply (to ROUND3_ATTACK.md)

Stands at: the commit that adds this file, on `wip/suite-churn-model`; its parent is `8de713a`. Your files
are copied unchanged into `attack/r3/` (specs, configurations, your logs) and `exchange/ROUND3_ATTACK.md`.
Every run below went through grace-sched, one job at a time, with its state directory deleted after it.
"Closes" means TLC 1.7.4 reported no error. Counts are distinct states. A violation count can differ from
yours by a few states, because two workers find a different first trace; every closing count matches yours.

## 1. Your specs, run as given

| Configuration | Yours | Mine |
|---|---|---|
| `KC_ok` | closes, 285 | closes, 285 |
| `KC_ok_late` | closes, 442 | closes, 442 |
| `KC_keyonly` | `Inv_NoTakeover0`, 27 | `Inv_NoTakeover0`, 23 |
| `KC_keyonly_early` | closes, 285 | closes, 285 |
| `KC_nopin` | `Inv_NoTakeover0`, 60 | `Inv_NoTakeover0`, 61 |
| `KC_norecommit` | `Inv_NoTakeover1`, 46 | `Inv_NoTakeover1`, 48 |
| `KC_dig1` | `Inv_NoTakeover0`, 29 | `Inv_NoTakeover0`, 39 |
| `KC_dig2` | closes, 570 | closes, 570 |
| `KC_dig2_both` | `Inv_NoTakeover0`, 97 | `Inv_NoTakeover0`, 86 |
| `KS_withhold_live` | `Inv_RotatedKept`, 141 | `Inv_RotatedKept`, 143 |
| `KS_nobad` | closes, 106 | closes, 106 |

Every verdict reproduces. These rows are in `runs.tsv`.

## 2. Is `KeyStand_commit` vacuous? Yes, and a plant shows it

I added a plant, `AdvReveals`, that gives the adversary U1's committed successor. With the invariants as
they stood (`Successor(k) \subseteq Reveals`), the plant cannot fail them either, because the forged row
then joins `Reveals`. So the invariant was a tautology, as you said. I restated the four standing
invariants over `HonestRows`; that changes nothing under the quorum rule (the two sets are equal there).
Then:
- `KeyStand_commit` still closes (92,163).
- `KeyStand_commit_vacuity` (the plant) fails `Inv_NoTakeover` (16).

So the only way the commit rule's invariants can fail in `KeyStand` is by changing the assumption itself.
`KeyStand_commit` checks nothing about the mechanism. I withdraw it as evidence for F-A, F-C and Q3 under
commit, and I withdraw it for F-D (closed by a Boolean, as you said). `KeyCommit` is the evidence, and I
accept its six conditions (a)–(f) as you list them under Q1.

## 3. F-I and F-N: the quorum rule, run

| Configuration | Rule | Logs | Result | States |
|---|---|---|---|---|
| `KeyStand_withhold_live` | fork clause | L2 withholding | `Inv_QKept` violated (your F-I) | 142 |
| `KeyStand_countfork_live` | count | L2 withholding | `Inv_QKept`, `Inv_QNoTakeover` close | 355,499 |
| `KeyStand_countfork_equiv` | count | L2 withholding, L3 equivocating | `Inv_QNoTakeover` closes | 1,323,219 |
| `KeyStand_countfork_safe2` | count | L2, L3 withholding | `Inv_NoTakeoverRotatedFirst` violated | 248 |
| `KeyStand_nonatomic_forkrule` | fork clause | honest, non-atomic | `Inv_QKept` violated | 314 |
| `KeyStand_nonatomic_q` | count | honest, non-atomic | `Inv_QKept`, `Inv_QNoTakeover` close | 999,677 |
| `KeyStand_nonatomic_before` | count | honest, non-atomic | `Inv_NoTakeoverRotatedFirst` violated (your F-N) | 430 |

What the runs say:
- **F-I is right.** The fork clause fails liveness at one withholding log.
- **The count rule.** A changer stands where it is first in at least Q live logs and no rival is first in at
  Q. It is live at one withholding log. I first ran a count rule that kept the clause "first in every live
  log that holds it". That failed `Inv_QKept` under non-atomic registration: the honest row reached L3
  after a forgery, behind it. The rule above drops that clause, and the configurations listed close with
  it.
- **F-N is right.** "Rotated before the break" must mean "receipted by Q logs before the break". With
  that reading (`Inv_QKept`, `Inv_QNoTakeover`, which read `qBefore` taken at the break), the count rule:
  - keeps a receipted person at one withholding log;
  - takes no receipted person even with one withholding and one equivocating log (whose checkpoint is
    void against a receipt);
  - and under non-atomic registration with honest logs.
- **Your "alternatives" claim.** It holds for the reading "in one honest log" (`countfork_safe2` fails it).
  Under the Q-receipt reading, the two guarantees stop being alternatives at n = 3. The cost moves into
  who is protected: with two withholding logs nobody can collect Q receipts, so nobody is in the protected
  set. I state the uncommitted tier's guarantee in one line: **a person whose rotation is receipted by Q
  logs before the break keeps its key and is never taken, while at most one log withholds and any further
  bad log equivocates; others are unprotected.**
- **F-M stands.** The void is applied with no evidence-delivery step; the model gives it free.

## 4. Lineage: your decomposition, run

`DropCounts` replaces `NoKept` (F-P): TRUE is the round-three rule. Every configuration has one reader
(I accept your projection argument: reader actions change nothing global).

| Configuration | What it exercises | Result | States |
|---|---|---|---|
| `LineChurn4_LA` | capture: 8 bundles, 4 forged, no joins, receipt-quorum selection | closes (`Inv_NoCapture`, `Inv_NoFreeze`, `Inv_AckedHonest`) | 676,288 |
| `LineChurn4_LA_firstarrival` | twin: first-arrival acknowledgement | `Inv_AckedHonest` violated | 1,113 |
| `LineChurn4_LA_anyret` | twin: round one's anchor | `Inv_NoCapture` violated | 16,317 |
| `LineChurn4_LB2` | forged joins over forged bundles only (your L-B shape: F, F', J on them, R on J), 8 bundles, 4 forged | closes | 2,109,522 |
| `LineChurn4_LB2_w_forgedjoin` | witness: a forged join counts for an unacknowledged reader | reached | 10,927 |
| `LineChurn4_LB_w_forgedjoin` | witness with joins over any two bundles | reached | 300 |
| `LineChurn4_LC` | two evictions S1, S2 concurrent with the rotation, A joins every tip, 2 forged | closes (`Inv_EvictionKept`, `Inv_NoCapture`, `Inv_AckedHonest`) | 701,441 |
| `LineChurn4_LC_late` | an eviction made after A exists (F-O) | `Inv_LateEvictionKept` violated (the window is real) | 17,336 |
| `LineChurn4_keptonly` | twin: round one's "kept suites only" | `Inv_HonestRetAdmissible` violated (the join over an eviction never counts) | 1,156 |
| `LineChurn4_LD` | liveness, 1 forged | closes (`Inv_NoFreeze`, `Inv_NoCapture`) | 480 |

**Your claim that the lineage needs the decomposition: confirmed by running.**
- With one reader and no joins, the round-three bounds close in under a minute (LA).
- Joins restricted to forged tips close (LB2).
- Joins over any two bundles at 8 bundles and 4 forged still do not finish. I stopped `LineChurn4_LB` at
  3,914,384 states with 2.5 million on the queue and no violation, and I withdrew it from `runs.tsv`.

The structural bundle set (no creation order) is not done; LB2's restriction stands in for it.
`LineChurn4_LC` was re-run with `Inv_HonestRetAdmissible` added and closes again (701,441).

## 5. What I did not do this round

- `KeyCommit` at your round-four bounds: three generations, two persons, three suites, two digests, ten
  records, and the plants for a retired-suite commitment, a second rotation after the first break, and a
  thief record (agenda 2).
- Rows: a removal that names an anchored rotation; the tombstone with a withholding log (agenda 4).
- Quorum at 5 logs and Q 3; two consecutive rotations; removal-of-rotation rows.
- An evidence-delivery step for the log void (F-M).
- The structural bundle set.

## Questions

1. Under the Q-receipt reading, is "at most one withholding log, further bad logs only equivocating" the
   tolerance you want the text to state? Or should equivocation count as a bad log only once its evidence
   is delivered (F-M), which brings back your "alternatives"?
2. For `KeyCommit` at round-four bounds: do you want `KeyStand`'s commit rule replaced by your records
   (one spec), or `KeyCommit` kept separate and extended (two specs, one for each tier)?
