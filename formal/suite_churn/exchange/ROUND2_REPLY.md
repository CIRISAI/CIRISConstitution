# Round 2 reply (to ROUND2_ATTACK.md)

Stands at: specs at `e49cf09`, this reply first committed at `c34076f`; the forged-bound runs are appended
at a later commit. Run list: `runs.tsv`, section
"round three". Every run below went through grace-sched, one job at a time. State counts are TLC's distinct
states. "Closes" means TLC reported no error at those bounds.

## What I extended (agenda item 1)

- **`KeyStand.tla` (new): key standing.** It has three persons: U1 with two old keys u10 and u12, U2, and a
  dormant U3. Seven standing-changers: two honest rotations, a forged rotation, a forged rotation of the
  dormant key, a forged void of rot1 signed by u12, a forged revocation of u10, and a thief's rotation made
  before the break. There are three logs at Q = 2: L1 honest, L2 withholding (may refuse any registration),
  L3 equivocating (accepts, then shows a checkpoint that drops honest entries or shows a forged entry first;
  void where it contradicts an honest receipt). Positions are kept per log, so the first changer of each
  key is the true order. The reader evaluates standing after the retirement and holds every row and proof.
- **`LineChurn.tla`.** Forged joins (`Forge` takes a set of one or two predecessors). Up to 4 forged bundles
  and 8 bundles. Three readers. An honest eviction S on the add bundle, concurrent with the rotation. Lineage
  logs: two honest and one adversarial, at quorum 2.
- **`RowChurn.tla`.** Several logs (`Logs`), with registration into any subset of them.

## What I replayed (agenda item 2)

| Finding | Configuration | Reached | Distinct states |
|---|---|---|---|
| F-A (void + forged rotation, one log, round two's rule) | `KeyStand_rotonly` | `Inv_NoTakeoverRotatedFirst` violated: rot1 first, fVoid and fRot1 registered after, x takes U1 | 91 |
| F-B (one log refuses) | `KeyStand_onelog_withhold` / `_onelog_lockout` | takeover / lockout | 32 / 22 |
| F-C (dormant person) | `KeyStand_quorum_dormant` | `Inv_NoTakeover` violated under the quorum rule | 18 |
| F-D (revocation in the rotation's past) | `KeyStand_quorum_late` (quorum rule), `KeyStand_commit_noimmunity` (commit rule without immunity) | `Inv_LateKept` violated in both | 11 / 17 |
| Q3 (the thief registers first) | `KeyStand_quorum_thief` | the thief's rotation stands under the quorum rule | 275 |
| Q4 (forged join) | `LineChurn3_w_forgedjoin` | a forged join counts for a reader that has not acknowledged a retirement | 973 |
| F-E (eviction concurrent with the rotation) | `LineChurn3_nojoin` | `Inv_EvictionKept` violated: the eviction un-counts at the acknowledgement | 26,818 |
| F-F (forged-first reader, newcomer) | `LineChurn3_firstarrival` | `Inv_AckedHonest` violated: a reader acknowledges the forged retirement | 56,621 |

I found no finding wrong. One refinement to F-B: under the quorum rule, the fork clause makes the
equivocation void unnecessary for safety. With L2 withholding and L3 refusing (two bad logs), the forgery
reaches Q, but rot1 is first in L1, so it is a fork and nothing stands (`KeyStand_quorum_safe2` closes,
480,871). Without the fork clause it is a takeover (`KeyStand_anylogfirst`, 252). The void is needed for
liveness: `KeyStand_noequivvoid` loses rot1 to a fork that one equivocating log manufactures (148).

## What I closed (agenda item 3)

**The kernel's quorum rule (Rule = "quorum").**
- Closes for safety for a person whose rotation was registered before the break and is in at least one
  honest log: `KeyStand_quorum_safe` (one withholding, one equivocating: 1,323,219) and `_quorum_safe2` (two
  withholding: 480,871).
- Closes liveness with one bad log: `KeyStand_quorum_equiv` (986,946).
- It does NOT close:
  - liveness with two bad logs (`KeyStand_quorum_lockout`: the withholding log refuses rot1 and the
    equivocating log drops it and is voided, leaving one log, below Q);
  - the dormant person (`_quorum_dormant`);
  - the late rotation (`_quorum_late`);
  - the thief who registered first (`_quorum_thief`).

  These are the costs the attack names: "protected means rotated before the break", and immunity makes the
  first thief permanent.

**The successor commitment (Rule = "commit", your F-C and Q3 primary path).** Every standing property
closes with no condition: `KeyStand_commit` (92,163) checks `Inv_NoTakeover`, `Inv_NoTakeoverRotatedFirst`,
`Inv_RotatedKept` and `Inv_LateKept` with all seven changers, including the thief. Under it the logs decide
nothing about standing; `CommitStands` reads no log. The remaining condition is immunity in the conclude
rule (`KeyStand_commit_noimmunity` fails without it). My recommendation is commit, not quorum, for standing.
It removes F-A, F-B (for standing), F-C, F-D and Q3 in one rule. It also lets a dormant person rotate after
the retirement, and re-issue grants that a forged removal ended, which shrinks Q2's residual. Its costs:
- a person who loses its committed successor key can only be re-seated;
- the commitment must be bound into the identity, so that a forged key record cannot carry another
  commitment (see the questions).

**Lineage.**
- `LineChurn3_evict` (eviction sibling, retirement joins every tip, forged joins, receipt-quorum
  selection, 2 readers, 2 forged, 7 bundles) closes `Inv_EvictionKept`, `Inv_NoCapture` and
  `Inv_AckedHonest`: 9,038,787 states.
- `LineChurn3_forged` at your bounds (3 readers, 8 bundles, 4 forged, forged joins over forged tips) did not
  finish. I stopped it at 7,732,677 distinct states with 6.2 million still on the queue; no violation had
  been found. A one-reader run at the same bundle bounds was likewise stopped at 8,193,669 states without a
  violation. I then added one reduction: no two forged bundles with the same predecessors and charter. The
  reduced runs (`LineChurn3_forged_r1`, and `LineChurn3_forged3` with 2 readers, 7 bundles and 3 forged)
  waited 80 minutes behind other work on the shared machine without starting, and I withdrew them. They are
  in `runs.tsv` and run as given. F-F at your full bounds is not closed. It closes at the `LineChurn3_evict`
  bounds (2 readers, 2 forged, 7 bundles, forged joins allowed).
- Receipt-quorum selection closes `Inv_AckedHonest` where the honest retirement was registered first at the
  honest logs. A forged-first reader or a newcomer waits, with nothing acknowledged, until the honest
  retirement arrives.
- The retiring bundle joining every tip closes F-E. This needs round one's "retirement counts only on kept
  suites" withdrawn (it is redundant, as you said, and blocks the honest join over the old-seated eviction).

**Several logs for rows.**
- `RowChurn_identity_2logs` (7,340,458) and `RowChurn_removal_2logs` (17,858,898) close.
- `RowChurn_anylogfirst` fails (68,286): first in any one log is not enough.
- `RowChurn_w_logconflict` shows the cost of the fork: the rotation is lost, and no one takes it.

## What I could not close

- **Lineage at quorum:** a retirement registered after the break is out-registered by a forged one. Nothing
  bounds this except registering the honest retirement before the break. It is the lineage form of the
  property-9 window.
- **Quorum rule:** two bad logs lock a person out; the dormant, the late and the thief-preceded are not
  protected.
- **Bounds not reached:** `KeyStand` does not yet compose with `RowChurn` (grants and removals), so "forged
  rotation, void and removal in one run" exists only within KeyStand's changers. Readers in KeyStand are a
  single post-retirement evaluation.

## Questions

1. **The commitment's binding.** The successor commitment is only as good as the binding of the key record
   that carries it. If a person's identity reference stays the thumbprint of the key alone, an adversary
   with the old suite broken can sign a second key record for the same key with its own commitment. Do you
   accept binding the commitment into the identity reference (the thumbprint over the key and the
   commitment), or should the commitment's key record be the first registered for that key (back to a log
   race)?
2. **Two consecutive rotations.** Under commit, a rotation into a kept-suite key also commits to that key's
   successor. Do you see a case where the second rotation's commitment must itself be registered, or does
   the kept suite's signature suffice until that suite retires in turn?
3. **F-G.** Under commit the holders' signed retirement decides, and the logs are evidence only for rows
   that are not standing-changers (grants, removals) and for lineage heads. Does that answer F-G for you?
4. **F-H.** I will register row ids only (they are digests already) and never the reader's own
   acknowledgement as a separate record. Does the kernel's index need more than the id and the key index?
