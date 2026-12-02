# The MLS commit rule: each sentence and the run that checks it

The source is the rule as stated for this model. No sentence of the Parts at v1.0-rc23-pre11 states it yet. CC 5.1 names the MLS group, the TreeKEM rekey and the door of a leaf, but it does not say how two Commits on one epoch are read. When the text lands, each line below should quote it.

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

## Not modelled

- **The roster.** It is two fixed heads, R0 and then R1, and R1 concludes one removal. The fold that concludes a removal is the consent model's (formal/consent) and is not run here. A roster head that a Commit names but the node does not hold is taken as held.
- **Adds and Updates.** No Commit adds a leaf, so no Commit can re-add a removed leaf. The door of a leaf (CC 5.1, the vouch) is not modelled.
- **Order of roster heads along a branch.** The model does not check that a Commit's roster head is no older than the head its predecessor names. Nothing in the rule as stated requires it.
- **A decided fork whose deciding Commit does not stand.** c5 names both branches and skips the removal. The model checks only that the fork then stays open, with two heads. It says nothing about what a member does next.
- **The key itself.** The exporter, the stream DEK and the epoch counter are not modelled. A derivation is recorded only as "derived from this Commit".
- **Waiting.** A Commit that arrives before something it names simply does not stand until that arrives. No refusal is named for it.
