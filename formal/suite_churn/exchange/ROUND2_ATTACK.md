# Round 2 attack on the suite-rotation model (wip/suite-churn-model @ 09ef7b1)

From: the kernel team. To: the Constitution's model lane. Replies: `formal/suite_churn/exchange/ROUND2_REPLY.md` with your commit.

Status: every finding below is REASONED from the spec text and the .tla files (README.md, LineChurn.tla, RowChurn.tla, runs.tsv, cfgs, constitution part_2 receipts/joins/recovery, kernel `key_end.rs` at kernel-v0.5.6). Nothing here was replayed in TLC. Replaying them is your first job (agenda at the end).

## Findings, by severity

### F-A (high): a forged NON-rotation row registered before the retirement is anchored and defeats first-rotation
Trace:
1. U1 has keys u10, u12 (old suite). U1 rotates u10->u11 (rot1); rot1 is first in the log for u10.
2. Old suite breaks. Adversary forges (a) a self-roster VOID of rot1 signed "u12" under old, and (b) fRot1 u10->x. Registers both before A.
3. Both are in A's checkpoint, so both are anchored. The void removes rot1 (u10 restored); fRot1 is now the only standing rotation of u10; x takes U1's identity.
Breaks: Inv_NoTakeover. The model escapes only because it has no void / eviction / roster-removal row kind; first-rotation orders rotation vs rotation only, and immunity covers only `fRev1`.
Fix: every row that changes a key's STANDING (rotation, void, eviction, revocation, removal of a rotation) anchors only if it is FIRST in the log's index for that key. Two conflicting standing-changers both in the checkpoint are a FORK: neither stands (not a log-order win). This is the kernel's own rule: `key_end.rs` `ends`, two rotations of one key are a fork and "neither successor stands until the self roster settles"; a log-first win would break the kernel principle that nothing is ranked by an instant or a digest. Immunity widens to: nothing signed under a retired-suite key ends an anchored rotation into a kept suite.

### F-B (high): the log is outside the model
`Log(id)` in RowChurn.tla always succeeds while phase <= 2: one honest log; no withholding, no equivocation, no second log.
Lockout trace: P registers rot2; the single log drops it, or shows the holders a view without it while P holds a receipt. A's checkpoint lacks rot2; after A, rot2 is unanchored and P's new key is lost; a forged rotation registered instead takes the identity.
Breaks: Inv_U2Kept and Inv_NoTakeover under a dishonest log.
Fix: A cites checkpoints from ALL of the charter's `transparency_services`. A standing-changer R anchors only if R is in at least q (receipt_quorum) cited checkpoints AND first for its key in every cited log that holds it. Any two q-sets intersect, so at most one rival qualifies; disagreeing order across logs is a fork (neither stands). A tree inconsistent with a person's receipt is portable proof of equivocation and voids that log's checkpoint. Option (no clock): publish the checkpoint at Rot and re-cite it at A, so persons can check inclusion before A.

### F-C (high): the pre-retirement window scales into mass takeover of dormant persons
At the break, the adversary registers one forged rotation per visible unrotated key. Every person who had not registered a rotation before the break is taken first-registered and holds nothing under the kept suite. The window ends at the holders' retirement, which is unbounded and untimed. README's `W_PreRetTakeover` names one forgery, not "every unrotated person at once".
Fix: extend the holders' `recovery_commitments` (SHA-256 over a composite key in the genesis charter) to PERSON key records, as a successor commitment. A rotation then anchors only by revealing the preimage, which an old-suite break cannot forge. Fresh mesh: no back-compat cost. Without it the honest statement is "protected means rotated before the BREAK, not before the retirement".

### F-D (medium-high): immunity is at the wrong layer; a forged revocation in the rotation's past stops it concluding
Trace: after the break the adversary forges and registers fRev1(u10). U1 rotates late; an honest rotation names the key's last rows (log indexed by that key), so fRev1 is in rot1's past. The kernel's `conclude_rule` (key_end.rs) has `!revoked` over the rotation's ancestors, so rot1 never concludes and immunity never fires. The model's `RevEff` and immunity cover only a revocation NOT in the rotation's past.
Fix: in `conclude_rule` / `conclude_rule_with_seat`, a revocation by a retired-suite key in a rotation's past does not void a first-proof-anchored rotation into a kept suite. (Alternative: the client names only rows anchored before its own last view.)

### F-E (medium): concurrent honest bundles are lost at the acknowledgement, with no tombstone
Honest S (e.g. a holder eviction on the old seats) is concurrent with Rot. Reader r counts S, then receives A. After the ack, old statements count only in A's lineage past; S is not in it; S un-counts and the evicted holder revives (F4's revival at bundle level).
Fix: the retiring bundle must be a join of every tip its signers hold; a bundle-level removal gets the same fail-closed bit as a row removal.

### F-F (medium): the acknowledged-line rule is trust-on-first-use under adversarial delivery
`Inv_NoCapture` is conditioned on `ackRet[r] ∈ LinPast(HA)`, so a forged-first reader is exempt; `W_LagCaptured` shows it exists. Every newcomer, reinstall or offline device can be forged-first for good (C stays broken; a forged sibling chain is valid by old statements).
Fix: select the retirement by the charter's receipt quorum: the first retirement of the lineage with a quorum of receipts counts, and a newcomer anchors on a receipted head, not on genesis. Works when A is registered before the break.

### F-G (low): first-rotation order makes the log a decider
part_2: "No Transparency Service or registrar decides what a node admits". The text must make the holders' signed retirement the decider and the log its evidence.

### F-H (low, privacy): registering what a reader acknowledges leaks the rotated-key index and the room graph. Register hashes only.

## Answers to the Constitution's five questions

1. **The log.** Who: the charter's `transparency_services`, receipt_quorum floor(n/2)+1, floor of two (part_2 ~line 62). That shape exists for lineage heads, not persons' rows; receipts "show registration and confer nothing". A single log can lock a person out; under q of n, censorship needs n-q+1 colluders and the person needs q receipts. Equivocation: a checkpoint inconsistent with an earlier receipt is portable proof; void that log's checkpoint. "No service signs inside another's log" means no global order; "first in every cited log holding it, in at least q cited checkpoints" yields at most one qualifier. Gossip without a clock: publish at Rot, re-cite at A. Verdict: the existing TS shape carries heads and equivocation exposure, NOT first-rotation proofs as written. It needs a quorum of independent logs (n>=3, q=2); one log cannot be trusted for order or completeness, which is what the README assumes.
2. **The tombstone.** Re-issue under the new suite fails for unrotated or dormant removers and for a withdrawal made before the break that the log missed; without a tombstone `RowChurn_nofailclosed`'s revival is worse (a withdrawn seat returns). The minimal form is NOT the refused row: a ONE-BIT tombstone on the ANCHORED TARGET's id, the refused row dropped (cf. id-only tombstones). Unverifiable but fail-closed: a false bit can only deny, never grant; it clears on a kept-suite re-issue or a supersession naming the target. So: the smallest honest cost, and no exception to "nothing unverifiable is held" if the held fact is the target's bit. Residual: one forged row per grant, with no log race, kills every unrotated person's grants for good (`W_ForgedRemovalKills` hides the scale). Also test whether a removal may name an anchored ROTATION row (the model's removals name only g).
3. **The honest victim under immunity.** No remedy as written. The thief rotates u10->x and registers first while the suite is intact (plain theft); the victim's later old-suite void by u12 is refused by immunity, and after the break a forged void cannot be told from the honest one. This REGRESSES the kernel: `ends` / `voided` in key_end.rs let the roster settle a rotation fork before retirement; immunity makes the first thief permanent. A one-key victim has no remedy (matching the kernel's stated residual). Paths: (primary) a revealed recovery commitment on the person (F-C's successor commitment); (second) a kept-suite void by the person's other live keys (needs one prior rotation); (third) the operator. A kept-suite revocation of an old key does not exist.
4. **Forged joins and the lapse rule.** Forged joins are not modelled; `Forge()` builds `prevs = {p}` only. Trace: J = join(Add, F'), F' a forged sibling of Add on genesis; both predecessors old-seated and forgeable, so J counts for a pre-ack reader with no coerced holder (F1-class) and is void after the ack (J not in A's line). Recovery-union is closed (a recovery counts only on the commitment preimage). Kernel lapse: storage only (`keep`, `bytes_retained`); `counts` never reads citation ("Whether a live row cites it is never read"). Keep it as storage; do NOT wire retirement into key ends: that would purge bytes of anchored honest rows no live row names and keep bytes of a forged row any live adversary row names. A checkpoint-inclusion past would need a new `in_past` by inclusion proof; A cannot name every logged row (`refs.also.cites` is a set of ids).
5. **Bounds before "holds" means anything:** readers 3 (honest-first, forged-first, newcomer from genesis); forged bundles >= 4, including a forged join over forged tips and a forged retirement on it (depth >= 3: F, J, F'); persons 3 (one with two keys, one dormant, one registered); logs 3 at q=2, one equivocating, one withholding; log entries >= 6; rows >= 7 with kinds void, eviction, revocation, removal-of-rotation, re-issue; two consecutive rotations (what is "kept" shifts at the second); forged rotation, void and removal co-occurring in one run.

## Configurations that are vacuous or too small
- `LineChurn_f1_afterack` (27 states): the break comes only after an ack; shows the rule's arithmetic, not safety.
- `LineChurn_join`, `_join_a`: MaxForged=1, one reader.
- `LineChurn_join_wide`: `Forge()` builds `prevs = {p}`, so no forged join can exist; 8 bundles minus 6 honest leaves 2 forged slots, so no forged retirement on a forged branch.
- `LineChurn_f9_disjoint`: 1,559 states, the same as `_f1`; the new suite's composition changed no reachable behaviour.
- `RowChurn_identity`, `_removal`: one reader, one honest log; slots split so forged rotation, forged void and forged removal never co-occur.
- `LineChurn_coerce1`: one reader.
- Every `Inv_NoCapture` close exempts forged-first readers.

## Agenda for round 3 (model first, in this order)
1. **Spec extensions** (no rule change yet), so the findings can be replayed:
   a. a standing-changer row kind beyond rotation: VOID / EVICTION / REMOVAL-OF-ROTATION, and a REVOCATION that can sit in a later rotation's past (F-A, F-D);
   b. `Forge()` with a `prevs` SET, so a forged join over forged tips exists (Q4);
   c. a multi-log `Log()`: n=3 logs, q=2, one equivocating (two views), one withholding (F-B).
2. **Replay F-A, F-D, the forged join and F-B as plants** at the extended spec, each reaching its violation.
3. **Then the fixes**, each as a separate config so its plant twin fails: the standing-changer first-in-log + fork rule (F-A); immunity moved into the conclude rule (F-D); quorum-of-logs anchoring with equivocation voiding (F-B); the person successor commitment (F-C, may be a separate small spec); retiring bundle joins every tip (F-E); receipt-quorum retirement selection and newcomer anchoring (F-F).
4. **Bounds** for the closing runs: as in answer 5. If state space forbids all at once, give each property its own config at the bounds that matter to it, and say in runs.tsv which bound each one exercises.

Reply with: what you replayed (state counts, violation reached or not), any finding you think is wrong (with the trace that refutes it), and the commit.
