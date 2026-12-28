# formal/mls_commit: two Commits on one epoch, read on rows

`MlsCommit.tla` reads MLS Commits as rows. Each Commit names a roster head (`refs.head`), the Commit it extends (`refs.prev`), and possibly further Commits (`refs.further_prev`).

- A fork stands as two branches.
- A later Commit that names both branches decides the fork.
- A Commit stands only where it realises every removal concluded in the past of its roster head, and only where everything it names stands.
- A call key is derived only from a standing branch.

The state is the order in which a node received the Commits, plus the set of Commits it derived a key from. TLC explores every arrival order. RULE.md maps each sentence to its run and lists what is not modelled. The rule is in CC 5.1.

`ended_leaf.py` is a second model in this directory: the paragraph of CC 5.1 on a Commit of a leaf that has ended, enumerated over every set of rows a reader may hold (eleven small worlds, 57 checks, nine planted readings that each fail the check written for them). It has what the TLA model lacks: a sender for each Commit and the ends a reader holds. `python3 -I formal/mls_commit/ended_leaf.py` runs it in a few seconds.

The universe has six Commits on a first epoch `g`:

| Commit | What it is |
|---|---|
| c1, c2 | a fork, at roster head R0 |
| c3 | a Commit at R1 that skips the removal of l2, which R1 concludes |
| c4 | the Commit that decides the fork and removes l2 |
| c5 | a join that skips the removal |
| c6 | a Commit that removes l2 but stands on c3 |

## Run

    grace-sched run --owner CIRISConstitution -- bash formal/mls_commit/run_tlc.sh /path/to/tla2tools.jar

| Configuration | Expected | Distinct states | Time |
|---|---|---|---|
| `MlsCommit_all` | closes | 8,133 | 3 s |

## Plants (each must fail its property)

| Plant | Property |
|---|---|
| `skip_removal` | `Inv_NoRemovedLeaf` |
| `names_need_not_stand` | `Inv_LineageClean` |
| `rank_by_arrival` | `Inv_OrderFree` |
| `rank_by_instant` | `Inv_InstantFree` |
| `rank_by_digest` | `Inv_DigestFree` |
| `join_reads_prev_only` | `Inv_DecidedOneHead` |
| `key_from_held` | `Inv_KeyFromStanding` |

## Witnesses (each must be reached)

| Witness | What it reaches |
|---|---|
| `W_TwoBranches` | two heads at once |
| `W_Decided` | the deciding Commit as the head |
| `W_KeyOnFork` | a key derived on each branch of an undecided fork |
