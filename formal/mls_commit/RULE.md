# The MLS commit rule: each sentence and the run that checks it

The source is CC 5.1. The first table gives the rule of two Commits on one epoch as it is stated for `MlsCommit.tla`. The second quotes the paragraph of CC 5.1 on a Commit of a leaf that has ended, which `ended_leaf.py` enumerates.

A sentence counts as checked only where a planted break fails the run cited.

| # | Sentence | Checked by | Plant that fails it |
|---|---|---|---|
| 1 | A Commit names its roster head in `refs.head`, the Commit it extends in `refs.prev`, and optionally further Commits in `refs.further_prev`. | the shape of every Commit in `MlsCommit.tla` (`Head`, `Prev`, `Further`) | — (structure) |
| 2 | Two Commits on one predecessor both stand, as two branches. | `MlsCommit_W_TwoBranches` reaches two heads; `MlsCommit_all` holds `Inv_OrderFree`, `Inv_InstantFree` and `Inv_DigestFree` with both branches present | `MlsCommit_rank_by_arrival`, `MlsCommit_rank_by_instant`, `MlsCommit_rank_by_digest` |
| 3 | A later Commit that names both branches decides the fork. | `Inv_DecidedOneHead` in `MlsCommit_all`; `MlsCommit_W_Decided` reaches the deciding Commit as the head | `MlsCommit_join_reads_prev_only` |
| 4 | A Commit stands only where it realises every removal concluded in the past of its roster head. | `Inv_NoRemovedLeaf` in `MlsCommit_all` | `MlsCommit_skip_removal` |
| 5 | A Commit stands only where every Commit it names stands. | `Inv_LineageClean` in `MlsCommit_all`: c6 removes the leaf itself, but it extends c3, which skipped the removal | `MlsCommit_names_need_not_stand` |
| 6 | A call key is derived only from a standing branch. | `Inv_KeyFromStanding` in `MlsCommit_all`; `MlsCommit_W_KeyOnFork` derives a key on each branch of an undecided fork | `MlsCommit_key_from_held` |
| 7 | No instant, arrival order or digest changes which branch stands. | `Inv_OrderFree`: any two neighbours in the arrival order can be swapped, which generates every permutation. `Inv_InstantFree` and `Inv_DigestFree` assign the instants and digests the other way round. | the three rank plants |

## A Commit of a leaf that has ended (CC 5.1)

The first table reads a Commit at the roster head it names. A leaf that has ended names an older head, so by those rules alone its Commit stands: it forks the group, again after every deciding Commit since it keeps its leaf on its own branch, and each standing Commit spends the KeyPackages it names. The paragraph of CC 5.1 closes that. `ended_leaf.py` enumerates it over every set of rows a reader may hold, in ten small worlds of one group each, 46 checks (`python3 -I formal/mls_commit/ended_leaf.py`).

| # | Sentence of CC 5.1 | Checked by | Plant that fails it |
|---|---|---|---|
| 8 | "A leaf has one such end or several: a device that leaves withdraws its vouch as well, and a member seated again can be removed again." | the worlds' ends: T (two ends of one leaf), R (removed again) | — (structure) |
| 9 | "A Commit is *stale* where its sender's leaf has an end that the reader holds and that the Commit does not have in its past." | B1, R2 | `no_past`: the one who came back never commits again |
| 9b | "A Commit that has an end of its sender's leaf in its past stands only where a return of that leaf after that end is in its past too. Otherwise it does not stand, nothing built on it stands, and it realises nothing." A Commit's past holds the past of every Commit it names. | A1, A5, R1 | `self_realise`: a leaf names its own end, takes itself out, and so settles what it sent and spends (A1); such a Commit stands (A5) |
| 10 | "A *realiser* of an end is a Commit that has the end in its past and is not itself stale. It realises the end in its own group ... It is read from the Commit's past and its tree, never from which Commit took the leaf out" | X1, X2, X3; every world is one group | `no_clean`: an ended device strikes the line everybody is on (E1) |
| 11 | "An end is *realised* in a group where a realiser of it in that group stands by the other rules of this section." | G1: this is what makes the answer one answer | `exists_striker`: two answers for one set of rows (G2) |
| 12 | "A stale Commit is *settled* where it is in the line of a standing realiser of any end it lacks, and there it stands as history. The question is asked of the leaf and not of each end" | A2, C1, D3, T1, R1 | `per_row`: a late second end of the leaf, which its holder sends when it likes, makes a settled line wait with no head (T1), and a second removal makes the first line wait (R1) |
| 13 | "A stale Commit that is not settled does not stand where an end it lacks is realised, and nothing built on it stands." | A1, D2, G3, G4 | `today`: the ended leaf's Commit is a head and spends (A1); `exists_striker`: the line above it falls though a member realised over it (C1) |
| 14 | "Where none of those ends is realised it *waits*, and so does everything built on it. A waiting Commit is the head of no branch and spends no KeyPackage, and no new key is derived under it." | A3, C0, D1, E2, F1, R1 | `strike_all`: the line everybody is on stops standing (A3); `today`: the Commit spends before anybody realises the end (A3) |
| 15 | "The Commits that stand are the largest set that meets these rules, so the rows a reader holds give one answer." | G1 for every set of rows held in every world: the largest consistent set exists and is the one computed | `exists_striker` (G2) |
| 16 | "A stale Commit is no realiser, so a leaf that has ended strikes no Commit with the end of another leaf." | E1 in four worlds | `no_clean` |
| 17 | "A reader that does not hold the end reads the Commit by the other rules alone." | A4, X3 | — |
| 18 | "Where every leaf that could commit has ended, nothing is realised and the Commits wait for good" | F1 | — |
| 19 | "For a reader that has a start, a Commit's line ends at that start. So a start whose sender's leaf has not ended stands for that reader, whatever waits beneath it." | J1, J2, J3, J4 | `start_line_read_on`: the start waits on a Commit its reader cannot read |
| 20 | "A realiser that the reader sends above it settles the line for every reader." | J5 | — (it is clause 12 over the reader's own Commit) |
| 21 | "A start is read by this paragraph as any Commit is: one that an ended leaf sent waits or does not stand, and it is a start still." | J6 | `start_exempt`: the ended device's Commit stands for the reader it let in |

What follows, as the checks show it:

- Between holding an end and holding the Commit that realises it, the Commits that leaf sent wait, the earlier ones included. Where the member that leaves made the line everybody is on, that line waits until one member commits. The key in use stays in use (A3).
- A device that realises the end at an older Commit strikes the ended leaf's later Commits, those from while it was seated too (D2). A device on that later line saves it by realising the end there, and the two lines are then two branches (D3).
- The ended leaf still gets a Commit in where it reaches a member before the end does and that member realises above it (C1). It becomes history.
- Two branches that each hold a Commit the other end cuts both stop standing until a member realises the missing end on one (G3, G4).
- A joiner let in above an ended device's Commit goes in: its start stands for it while the same rows wait for a member that reads the whole line (J1, J2). Where the end is realised on another branch, the joiner's start stands for the joiner alone until it realises the end there itself, and the two lines are then two branches for everybody (J4, J5).
- A joiner that the ended device itself let in has a start that waits. It stands once a member realises the end above it, and it is out where the end is realised elsewhere (J6).

Not modelled here: two groups of one room, so that a realiser in one realises nothing in the other; the lapse of a vouch's term, which is read by the Commit's instant and is not an end row; the duty to realise an end, the coalescing window and which member commits first; which Commit is a reader's start, which is given to world J (the four cases are the kernel's commit model's), and so the sentence that a case of a start asks with the ends read; Adds and Welcomes beyond a start; and MLS itself, where a tree is a set of leaves as in `MlsCommit.tla`. No reference kernel computes the rule (CC 8.3.4).

## Not modelled

- **The roster.** It is two fixed heads, R0 and then R1, and R1 concludes one removal. The fold that concludes a removal is the consent model's (formal/consent) and is not run here. A roster head that a Commit names but the node does not hold is taken as held.
- **Adds and Updates.** No Commit adds a leaf, so no Commit can re-add a removed leaf. The door of a leaf (CC 5.1, the vouch) is not modelled.
- **Order of roster heads along a branch.** `MlsCommit.tla` does not check that a Commit's roster head is no older than the head its predecessor names, and it has no sender and no end that a reader holds. `ended_leaf.py` reads those, in the section above.
- **A decided fork whose deciding Commit does not stand.** c5 names both branches and skips the removal. The model checks only that the fork then stays open, with two heads. It says nothing about what a member does next.
- **The key itself.** The exporter, the stream DEK and the epoch counter are not modelled. A derivation is recorded only as "derived from this Commit".
- **Waiting.** A Commit that arrives before something it names simply does not stand until that arrives. No refusal is named for it.
