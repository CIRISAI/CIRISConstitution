# Rows that state no placement: each sentence and the run that checks it

The minted trust root names five rows in its first bundle that state no `cohort_scope`: three holder records, one seat record and one seat binding. The model reads them under three sentences that are to land in CC 2.6.1.11, beside the sentences of CC 2.1, 2.4.1.1, 2.6.1.11 and 2.7 they meet. A sentence counts as checked only where a planted break fails the run cited.

## The sentences to land in CC 2.6.1.11

| # | Sentence (to land in CC 2.6.1.11) | Checked by | Plant that fails it |
|---|---|---|---|
| S1 | "A row a genesis bundle names MAY state no `cohort_scope`." | `Inv_RootReads` in `RootPlacement_all`, `RootPlacement_two` | `RootPlacement_no_sentence` |
| S2 | "The bundle that names it places it, at `federation`, and a reader reads it so wherever it holds that bundle." | `Inv_NoBorrowedPlacement` in `RootPlacement_adv`, `RootPlacement_adv_heal`: the placing bundle is one Valid under the reader's anchor, not one merely held | `RootPlacement_any_held` |
| S3 | "A row that states no `cohort_scope` waits on a genesis bundle that names it, and is read at `federation` once such a bundle is held." | `Inv_OrderFree` in `RootPlacement_all`, `RootPlacement_two`, `RootPlacement_ratchet` | `RootPlacement_refuse_wait`, `RootPlacement_refuse_unnamed` |

## The sentences of the Parts the model reads

| CC | Sentence | Where the model reads it |
|---|---|---|
| 2.1 | "REQUIRED, with no wire default. One of `self`, `family`, `community`, `affiliations`, `species`, `biosphere`, `federation`: the Scope axis of [CC 2.5](#2.5), a closed set of seven." | `RV`: a row stating `federation` is Valid there on its own; `no_sentence` reads a row stating none as failing the door |
| 2.6.1.11 | "Every row the bundle seats stands in `refs.also` under `cites`, by row id, and is never copied into the payload." | `Bun(b).cites` |
| 2.6.1.11 | "Those rows are the key record of each holder, seat and named Transparency Service, and the `transport_destination` binding of each seat" | `PlaceOf`: a key record of a listed holder, a seat row of a listed seat |
| 2.6.1.11 | "Each is checked by its own family's payload rule, as it is alone." | `RowOK`: a named row's door, read with S1 and nothing a reader holds besides |
| 2.6.1.11 | "`holders`, `serve_nodes` and `transparency_services` are disjoint, so a reader places each named row by its family and its author alone. A bundle that names a row with no place, or two rows for one place, concludes nothing." | `Unplaced`; `Inv_NoWiderDoor`, plant `wide_door`; `Inv_TwoRecords`, plant `place_by_held` |
| 2.6.1.11 | "The first bundle counts when every holder it lists has a valid statement over it, under the key its named key record holds. A later bundle counts when a strict majority of its predecessor's live holders have valid statements over it, each under the key the predecessor names. Each holder it adds signs it too, as does each holder whose recovery commitment it changes" | `BV`, step 6; BA adds a holder and does not count |
| 2.6.1.11 | "Each statement over a later bundle counts under the key the predecessor seats for its holder. A statement under any other key is refused alone, `statement_kid_not_iss`, since a holder's key changes only by a bundle. Outside a recovery, a later bundle may seat a holder at a new key only where that holder's statement under its current key counts in it." | `SeatRuleOK`, reading `SeatBy = "key"` |
| 2.6.1.11 | "`holder_not_genesis_key` reads as a holder record whose key is not the key the bundle in force seats for that holder, so a recovered holder's new record is its seat." | `SeatRuleOK`, reading `SeatBy = "key"` |
| 2.6.1.11 | "A holder's retired set holds every key the lineage seated it at and it left, and every recovery key a counted recovery of it spent." | `RetiredBy`, `SpentBy`; `Inv_NoSpend`, plant `recite_retires` |
| 2.6.1.11 | "An object-id anchor selects that bundle, and any other first bundle is void for the reader" | `BV`, step 3: AB is not anchored and concludes nothing |
| 2.6.1.11 | "A named row, a predecessor or a voice's key record that the reader does not hold answers Waiting on it, and nothing else does. A named row that is Invalid leaves the bundle concluding nothing, never refused for that row." | `BV`, steps 3 and 4 |
| 2.6.1.11 | "A count not yet met concludes nothing, and the bundle is held." | `BV`, step 6; B3m |
| 2.6.1.11 | "Every other answer from step 3 on is Waiting or concludes nothing." | `BV` gives Invalid only under the plant `recite_retires` |
| 2.6.1.11 | "Nothing roots without the first bundle." | `Inv_PastStillReads` |
| 2.4.1.1 | "A key renews by signing a further record that `supersedes` its own earlier record. Renewals that do not name each other all count, and the key lives to the greatest end they state." | constant `Superseded` |
| 2.4.1.1 | "A `key:record` whose `identity_type` contains `user` or `accord_holder` MUST NOT state `valid_until`, since no person loses their self to a clock." | holder records carry no end in the model |
| 2.7.2 | "Judging each row as it arrives, against what was admitted so far, is not a function of the rows: one set can give two answers in two arrival orders." | `Inv_OrderFree` |
| 2.7.3 | "Admission stops, and ends at one kept set, in every arrival order. A row waits for what it names." | `Inv_OrderFree`; S3 as a wait |
| 2.7.3 | "A row is never refused for what another row says" | plants `refuse_wait`, `refuse_unnamed` |

## Properties

| Property | What it says | Closes in | Fails under |
|---|---|---|---|
| `Inv_RootReads` | B1 and its rows read Valid, the rows at `federation`, wherever all five are held | `all`, `two`, `adv`, `adv_heal`, `row`, `ratchet`, `first`, `strict` | `no_sentence`, `reading_superseded_void` |
| `Inv_OrderFree` | two readers holding one set give one verdict; no Valid or Invalid verdict once given changes as more is held | as above | `refuse_wait`, `refuse_unnamed` |
| `Inv_NoBorrowedPlacement` | a row stating none is at `federation` only where a bundle Valid under the anchor names it | as above | `any_held` |
| `Inv_NoWiderDoor` | a bundle naming a row of a family it cannot place concludes nothing; such a row stating none is never at `federation` | as above | `wide_door` |
| `Inv_PastStillReads` | a reader holding B1, its rows, the re-signed rows, B2 and its statements roots on B2 through B1 | as above | `in_force_only` |
| `Inv_NoSpend` | a later bundle with its predecessor's holders, keys and commitments retires no key and spends no commitment | as above | `recite_retires` |
| `Inv_TwoRecords` | a held record of a named place that neither the bundle nor its lineage cites changes no bundle's verdict | as above | `place_by_held` |
| `Inv_NoNewUnplaced` | a row stating none is at `federation` only where the anchored first bundle names it | `all`, `two`, `adv`, `adv_heal`, `adv_content_invalid`, `row`, `first`, `strict` | `NoNewUnplaced_any` (S1 as written) |
| `Inv_HealthStays` | a Valid bundle with a healthy ancestor is healthy | `all`, `adv_heal`, `row`, `strict` | `HealthStays_any` (S1 as written), `HealthStays_first` |

## Witnesses

| Witness | What it reaches |
|---|---|
| `W_Healthy` | B2 in force, every row it names at `federation` (`W_Healthy`, `W_HealthyAbsent`, `W_Healthy_row`, `W_Healthy_first`, `W_Healthy_strict`); not reached in `W_HealthyAbsent_row` |
| `W_SilentInForce` | B2a in force, holder 3 having signed nothing (`W_SilentInForce`, `W_SilentInForce_first`); not reached in `W_SilentInForce_strict` |
| `W_Undo` | after B2, a later bundle in force names an unplaced row (`W_Undo`, `W_Undo_first`); not reached in `W_Undo_strict` |

## Where the text is silent or two sentences pull apart

1. **Seat by key or by row.** The text seats by key: "`holders` is the accord's roster and `serve_nodes` its seats, each a set of identity references", and a later bundle's statements count "under the key the predecessor seats for its holder". It does not say whether a later bundle may cite a different record of the same key without that holder's statement. Constant `SeatBy`. Health with two of three statements needs `"key"` (`W_HealthyAbsent` reached, `W_HealthyAbsent_row` not); with three statements both reach it.
2. **A superseded record a bundle names.** CC 2.4.1.1 says "Renewals that do not name each other all count", and is silent on whether a record that a later record `supersedes` still serves the bundle that names it by row id. Constant `Superseded`. Every closing run needs `"serves"`, or re-signed records that do not name the minted ones in `supersedes`; under `"void"` the root stops reading (`reading_superseded_void`).
3. **S3 and a row no bundle can name.** S3 reaches "A row that states no `cohort_scope`", every family. CC 2.1 makes `cohort_scope` REQUIRED. A content row stating none is Waiting under S3 as written and fails the door under CC 2.1. Constant `Content`. Both readings close (`adv`, `adv_content_invalid`); only the second gives such a row a final verdict.
4. **"Holds" in S2 and S3.** "wherever it holds that bundle" and "once such a bundle is held" read alone place a row by any held bundle. CC 2.6.1.11 keeps an unanchored first bundle void and an uncounted later bundle concluding nothing. The model places only by a bundle Valid under the anchor; `any_held` is the literal reading.
5. **"A genesis bundle" in S1.** Any bundle of the lineage. A later bundle may then name a new row that states no placement (`NoNewUnplaced_any`) and undo health (`W_Undo`). Constant `S1Scope`: under `"first"` no new unplaced row reads and a fresh reader still roots (`first`), and a re-cited minted row still undoes health (`W_Undo_first`); under `"strict"` health stays (`strict`) and a holder who signs nothing blocks every later bundle that keeps it (`W_SilentInForce_strict`).

## Not modelled

- **The seat binding.** The seat record and its binding are one row, SR. The binding's own rules (`binding_names_no_record`, `seat_record_ended`) are not run.
- **Custody, the payload's schema and the receipt quorum.** Steps 1, 2 and 5 of the order of verification are taken as passed.
- **Recovery, rotation and removal.** No bundle here changes a key or a commitment, and none removes a holder. `SpentBy` is empty by construction. A bundle that removes a silent holder is not run.
- **Statements.** Only B2's statements arrive as objects; every other bundle carries its statements with it.
- **Forks.** No run holds two Valid bundles on one predecessor except B3 and B3r in the ratchet universe; the reader then has two tips.
- **Two readers.** A verdict is an operator of the reader's held set, so two readers holding one set agree by construction. The clause of `Inv_OrderFree` that runs is the second: no final verdict changes as more is held, over every arrival order.
