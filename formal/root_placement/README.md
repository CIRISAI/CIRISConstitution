# formal/root_placement: rows a genesis bundle names that state no placement

The minted trust root (`genesis/humanity-accord-v1/package/`) names five rows in its first bundle that state no `cohort_scope`: three holder records, one seat record and one seat binding. CC 2.1 makes `cohort_scope` REQUIRED with no wire default. Three sentences, to land in CC 2.6.1.11, let those rows read:

- S1 "A row a genesis bundle names MAY state no `cohort_scope`."
- S2 "The bundle that names it places it, at `federation`, and a reader reads it so wherever it holds that bundle."
- S3 "A row that states no `cohort_scope` waits on a genesis bundle that names it, and is read at `federation` once such a bundle is held."

`RootPlacement.tla` checks that the minted root reads under them in every arrival order, that nothing borrows the placement, and that a re-scrub reaches a healthy root with no new first bundle. RULE.md quotes each sentence the model reads and the run that checks it.

## The objects

| Object | What it is |
|---|---|
| B1 | the minted first bundle, the reader's anchor, its three voices with it |
| H1, H2, H3, SR | the minted holder records and seat row (record and binding as one), no placement |
| H1p, H2p, H3p, SRp | each re-signed by its own key at `federation`, superseding the minted row |
| B2, V2_1..V2_3 | the healing bundle on B1, citing the re-signed rows, with one statement per holder; same holders, keys, seat and commitments as B1 |
| B2a | B2 with holder 3 silent: it cites H3 itself, and only holders 1 and 2 state over it |
| H1u, B3, B3m, B3r | a new unplaced record of k1; a bundle on B2 citing it; the same with its count unmet; a bundle on B2 re-citing the minted H1 |
| AB, AH | the adversary's own first bundle and its unplaced key record |
| X, BX | a content row with no placement, and a bundle on B1 that names it |
| BA | a bundle on B1 that adds the adversary as a holder, with only its statement |

## The path to health

1. Each holder signs a new key record of its own key at `cohort_scope` `federation`; the seat signs its key record and its binding again the same way.
2. Holders sign B2: `prev` B1, `version` 2, the same `holders`, `serve_nodes`, recovery commitments and charter, citing the re-signed records. A strict majority of B1's holders sign it under the keys B1 seats. Where a holder is seated by the row id cited and not by its key (`SeatBy = "row"`), every holder whose record B2 re-cites signs it too.
3. A reader anchored on B1 reads B1 through S1 and B2 by its count. B2 is in force and every row it names states `federation`.

## Run

    grace-sched run --owner CIRISConstitution -- bash formal/root_placement/run_tlc.sh /path/to/tla2tools.jar

runs.tsv lists every configuration, what it must show and what it showed.

## Results

| Configuration | Expected | Distinct states | Depth | Result |
|---|---|---|---|---|
| `RootPlacement_all` | closes | 8,192 | 14 | closes |
| `RootPlacement_two` | closes | 1,024 | 11 | closes |
| `RootPlacement_adv` | closes | 1,024 | 11 | closes |
| `RootPlacement_adv_heal` | closes | 16,384 | 15 | closes |
| `RootPlacement_adv_content_invalid` | closes | 1,024 | 11 | closes |
| `RootPlacement_row` | closes | 8,192 | 14 | closes |
| `RootPlacement_ratchet` | closes | 65,536 | 17 | closes |
| `RootPlacement_first` | closes | 65,536 | 17 | closes |
| `RootPlacement_strict` | closes | 65,536 | 17 | closes |
| `RootPlacement_HealthStays_any` | Inv_HealthStays | 64,855 | 14 | Inv_HealthStays violated, as required |
| `RootPlacement_NoNewUnplaced_any` | Inv_NoNewUnplaced | 65,407 | 15 | Inv_NoNewUnplaced violated, as required |
| `RootPlacement_HealthStays_first` | Inv_HealthStays | 64,852 | 14 | Inv_HealthStays violated, as required |
| `RootPlacement_W_Healthy` | W_Healthy | 8,181 | 13 | W_Healthy violated, as required |
| `RootPlacement_W_HealthyAbsent` | W_Healthy | 4,096 | 13 | W_Healthy violated, as required |
| `RootPlacement_W_Healthy_row` | W_Healthy | 8,192 | 14 | W_Healthy violated, as required |
| `RootPlacement_W_HealthyAbsent_row` | closes | 4,096 | 13 | closes |
| `RootPlacement_W_Healthy_first` | W_Healthy | 62,954 | 13 | W_Healthy violated, as required |
| `RootPlacement_W_Healthy_strict` | W_Healthy | 63,035 | 13 | W_Healthy violated, as required |
| `RootPlacement_W_SilentInForce` | W_SilentInForce | 512 | 10 | W_SilentInForce violated, as required |
| `RootPlacement_W_SilentInForce_first` | W_SilentInForce | 512 | 10 | W_SilentInForce violated, as required |
| `RootPlacement_W_SilentInForce_strict` | closes | 512 | 10 | closes |
| `RootPlacement_W_Undo` | W_Undo | 64,858 | 14 | W_Undo violated, as required |
| `RootPlacement_W_Undo_first` | W_Undo | 64,853 | 14 | W_Undo violated, as required |
| `RootPlacement_W_Undo_strict` | closes | 65,536 | 17 | closes |
| `RootPlacement_refuse_wait` | Inv_OrderFree | 33 | 6 | Inv_OrderFree violated, as required |
| `RootPlacement_no_sentence` | Inv_RootReads | 32 | 6 | Inv_RootReads violated, as required |
| `RootPlacement_any_held` | Inv_NoBorrowedPlacement | 19 | 3 | Inv_NoBorrowedPlacement violated, as required |
| `RootPlacement_in_force_only` | Inv_PastStillReads | 8,320 | 14 | Inv_PastStillReads violated, as required |
| `RootPlacement_refuse_unnamed` | Inv_OrderFree | 65,404 | 15 | Inv_OrderFree violated, as required |
| `RootPlacement_wide_door` | Inv_NoWiderDoor | 872 | 8 | Inv_NoWiderDoor violated, as required |
| `RootPlacement_recite_retires` | Inv_NoSpend | 20 | 3 | Inv_NoSpend violated, as required |
| `RootPlacement_place_by_held` | Inv_TwoRecords | 2,311 | 7 | Inv_TwoRecords violated, as required |
| `RootPlacement_reading_superseded_void` | Inv_RootReads | 2,251 | 7 | Inv_RootReads violated, as required |

Every configuration gives what runs.tsv expects (33 of 33). A witness gives its result as its property violated: the run reached the case it names. A witness that closes is not reached anywhere in its run.

## What the runs show

- **The minted root reads** under S1 to S3 in every arrival order, on one reader and on two, beside the adversary's own first bundle, a bundle that adds the adversary, and a bundle that names a content row (`all`, `two`, `adv`, `adv_heal`).
- **Health with no new first bundle.** B2 in force with every named row at `federation` is reached with three statements (`W_Healthy`) and with two of three (`W_HealthyAbsent`), same anchor, same holder keys.
- **Seat by key or by row.** Under seat-by-row, health with two of three statements is not reached (`W_HealthyAbsent_row` closes): the holder whose record is re-cited must sign B2. Under seat-by-key it need not.
- **A holder that signs nothing.** B2a, which cites that holder's minted record, comes into force under S1 as written and under the first-bundle reading (`W_SilentInForce`, `W_SilentInForce_first`); under the strict reading it never does (`W_SilentInForce_strict`).
- **S1 as written lets a later bundle place a new unplaced row** (`NoNewUnplaced_any`) and undo health (`W_Undo`, `HealthStays_any`). The first-bundle reading keeps the unplaced rows to the minted set (`Inv_NoNewUnplaced` closes in `first`) and a fresh reader still roots through B1 (`Inv_PastStillReads` closes in `first`), but a later bundle that re-cites a minted row still undoes health (`W_Undo_first`, `HealthStays_first`). Only the strict reading keeps health once reached (`Inv_HealthStays` closes in `strict`).
- **A superseded record.** If a record that a held record supersedes does not serve the bundle that names it, the minted root stops reading once a re-signed record arrives (`reading_superseded_void`).
