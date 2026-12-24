# No blob moves without a receipt, a small file in its row, and the blind door: the rule

Each sentence of the text is followed by the run that checks it: a configuration that closes at the stated
bounds, the plant (a broken rule) that must fail it, or the witness (the negation of a state the text names) that
TLC must report reached. A run is named by its configuration in `runs.tsv`. A sentence checked elsewhere names
the check. A sentence no run would fail on if it were broken is listed under "Not modelled" at the end.

The worlds (`ReceiptGate.tla`): two files, `dS` of at most 16,384 bytes and `dL` of more; the author `a`; a
member's node `b`; a shaped-only member's node `s`; an honest node `x` outside the audience; a rogue `o` outside
the audience that holds `dL`'s bytes and both file rows, signs reports about itself at any instant, mints
malformed file rows and pushes rows and bytes to anyone. Instants 0 and 1, the display window 0 (a report at 0
is stale at 1). `core` is a and b; `plane` is a and s; `rogue` is a, x and o (`rogue_t0`
with one instant). Rows move a class at a time (a file row, the row it names, an erasure record, or one
holder's custody reports, as the sender holds them at that moment).

## The receipt (CC 3.1.3.3)

1. A node's receipt for a blob is its own `custody:ack:v1` `here` report for the blob's digest, at the content's own scope.
   Checked by: `ReceiptGate_core` closes (the gates read the holder's own `here`); plant `ReceiptGate_offer_no_receipt` fails `Inv_OfferUnderReceipt`.

2. A receipt counts while it is held and its signer has not ended it: it is not withdrawn, and the same holder has signed no `none` for the same digest and scope at the same or a later instant.
   Checked by: `ReceiptGate_core`, `ReceiptGate_rogue_t0` close; plants `ReceiptGate_withdrawal_ignored` (fails `Inv_OfferUnderReceipt`) and `ReceiptGate_none_ignored` (fails `Inv_RecvUnderReceipt`: the rogue signs `none` and still sends).

3. Neither gate reads a clock; the 72-hour window is what a consumer reads to choose a holder and what a display shows, never a gate's.
   Checked by: `Inv_GateClockFree` in `ReceiptGate_core` (every answer of both gates is the same at every instant); plant `ReceiptGate_gate_reads_clock` fails it; witness `ReceiptGate_W_StaleOffers` (a receipt the display shows as unknown still lets its holder offer).

## Offer

4. A node offers a blob to a peer only where the peer is in the file row's audience.
   Checked by: `Inv_OfferInAudience` in `ReceiptGate_rogue_t0` and `ReceiptGate_rogue`; plant `ReceiptGate_offer_no_audience` fails it.

5. The plane allows the blob on that link at the file's whole size.
   Checked by: `Inv_ShapedNoLargeBytes` in `ReceiptGate_plane`; plant `ReceiptGate_plane_by_row_length` fails it.

6. The node holds its own receipt for it.
   Checked by: `Inv_OfferUnderReceipt` in every closing world; plant `ReceiptGate_offer_no_receipt` fails it.

7. Where only its own receipt is missing, the offer waits, `own_receipt_pending`; where no file row names the digest, `no_file_row`; where the node does not hold the bytes, `bytes_not_held`.
   Checked by: witnesses `ReceiptGate_W_OwnReceiptPending`, `ReceiptGate_W_NoFileRow`, `ReceiptGate_W_BytesNotHeld` (each answer is reached).

## Receive

8. A node receives a blob only where it holds a standing file row naming the digest and is in that row's audience, or the blob is refused, `unsolicited_blob`.
   Checked by: `Inv_AudienceOnly` in `ReceiptGate_rogue_t0` and `ReceiptGate_rogue` (the rogue hands the outsider the file row and the bytes); plant `ReceiptGate_recv_no_audience` fails it; witness `ReceiptGate_W_Unsolicited`.

9. It also holds a receipt by the sender for the blob. Where the sender is in that row's audience and its receipt is not yet held, the blob waits, `sender_receipt_pending`, and its bytes are not held while it waits. Where the sender is outside that audience or its receipt is ended, the blob is refused, `sender_no_receipt`, and is never held.
   Checked by: `Inv_RecvUnderReceipt` in every closing world; plant `ReceiptGate_recv_no_sender_receipt` fails it (the receiver takes the bytes before the sender's `here` reached it); witness `ReceiptGate_W_SenderNoReceipt` (a sender whose `here` is held and ended).
   The wait is a state of its own (`pend`), distinct from the refusal: `Inv_WaitHoldsNoBytes` (no bytes held while waiting) and `Inv_WaitInAudience` (only a sender in the audience is waited on) in every closing world; plants `ReceiptGate_wait_holds_bytes` and `ReceiptGate_outsider_waits` fail them; witness `ReceiptGate_W_SenderReceiptPending`.
   The wait ends in the blob held under the sender's receipt or in a refusal: `Act_WaitEnds` in every closing world (an ended wait has the bytes held, or the gate now answers a refusal; held bytes fall under `Inv_RecvUnderReceipt`); plant `ReceiptGate_wait_lapses` fails it. Every wait ends: `ReceiptGate_wait_live` closes (`Prop_WaitEnds`, under weak fairness of each node's custody reports reaching a receiver and of a wait's answer); plant `ReceiptGate_wait_never_ends` fails it.

10. The plane allows it as for an offer.
    Checked by: as sentence 5 (the rogue and the honest sender meet the same plane at the receiver).

11. On either side, a file row that waits on a row not held answers `wait_row`.
    Checked by: witness `ReceiptGate_W_WaitRow`.

## Then a receipt of its own

12. After the bytes verify, the receiving node signs its own `here`, and that report is what lets it offer the blob in turn; it signs `none` when it cuts the bytes.
    Checked by: witness `ReceiptGate_W_RelayOffers` (b, having received and signed, offers to a); `Inv_OfferUnderReceipt` (before signing it does not).

## A small file (CC 3.1.3.3, CC 3.1.3.4)

13. A file of at most 16,384 bytes is carried in its row; a request for its bytes as a blob is answered `bytes_in_row`, and neither gate is asked.
    Checked by: `Inv_NoSmallBlob` in every closing world; plant `ReceiptGate_small_blob` fails it (the author keeps a blob of the small file and the gates are asked); witness `ReceiptGate_W_BytesInRow`.

14. A file whose `size` is at most 16,384 bytes MUST carry `bytes`, and a larger one MUST NOT; a row that breaks this is refused.
    Checked by: `Inv_RowForm` in `ReceiptGate_rogue_t0` and `ReceiptGate_rogue` (the rogue mints both malformed rows); plant `ReceiptGate_form_unchecked` fails it.

15. A file row that carries `bytes` is erased by dropping the whole row; the withdrawal or the tombstone stays as the record; a node that holds that record does not keep the dropped row if it is offered again.
    Checked by: `Inv_ErasedGone` in every closing world; plant `ReceiptGate_readmit_dropped_row` fails it (the rogue offers the dropped row again).

16. A withdrawn or tombstoned blob is not live because a device still reports holding it; a device that drops a blob signs `none`.
    Checked by: `Inv_ErasedGone` (a node holding the erasure record holds no bytes); plant `ReceiptGate_erase_keeps_bytes` fails it.

## The plane of a file's bytes (CC 5.4.3)

17. A file larger than 16 KiB never crosses a shaped link, whole or in chunks; the plane of a file's bytes is decided by `size`, never by the row's encoded length.
    Checked by: `Inv_ShapedNoLargeBytes` in `ReceiptGate_plane`; plant `ReceiptGate_plane_by_row_length` fails it.

18. The row of a large file carries no bytes and rides a shaped link as any row does.
    Checked by: `ReceiptGate_plane_live` closes (`Prop_ShapedRowArrives` under weak fairness of the row's delivery); plant `ReceiptGate_large_row_not_shaped` fails it; witness `ReceiptGate_W_ShapedHoldsRow`.

19. A file of 16,384 bytes carried in its row fills 15 shaped frames, at the means and 95th percentiles the text gives per class.
    Checked by: `python3 -I formal/transport_tiers/frame_ab.py --check` (a bound of 64 KiB would give 51 frames and fail it).

## The blind door (CC 2.6.1.10, CC 2.7.1)

`BlindDoor.tla`: two nodes take in the same rows in any order; each row has a sealed member and, for each blinded
member, a form (absent, blind, clear) and a value held only as a disclosure that either node may fetch or erase.
Worlds: one row with two blinded members (`m2`), two rows with one (`i2`), two rows with two (`i2m2`).

20. A row that carries clear a member its family blinds is refused at the door, `blind_member_sealed`.
    Checked by: `BlindDoor_m2`, `BlindDoor_i2`, `BlindDoor_i2m2` close (`Inv_NoClearAdmitted`); plant `BlindDoor_admits_clear` fails it; witness `BlindDoor_W_Sealed`.

21. For the door's blind check, the caller states, for each member its family blinds, whether the row carries it absent, blind or clear.
    Checked by: `Inv_DoorIsStatement` in the three closing worlds (both nodes give the same answer on every row, whatever disclosures either holds); plant `BlindDoor_reads_disclosure` fails it; witness `BlindDoor_W_BlindAdmittedBothWays`.

22. No fold, verdict or admission reads a member that can be blinded, since a node that erased it and one that did not would otherwise disagree.
    Checked by: `Inv_SameVerdict` in the three closing worlds; plant `BlindDoor_fold_reads_blind` fails it.

## Checked elsewhere

23. CC 2.6.1.7 step 8: a held occurrence that does not cover the statement refutes nothing and the statement waits; an eviction is no fault there, and ends the statement's authority where it does not reach it and no later place on the roster is in its past; an occurrence of another identity refutes nothing.
    Checked by: `formal/causal_kernel/check_key_end.py`, section "of iss" (plants `occ_uncovered_refutes`, `occ_eviction_refutes`, `iss_occ_ignores_eviction`, `reach_by_instant`, `reach_ignored`, `occ_later_ignored`, `occ_other_identity_evicts`).

24. CC 2.7.5: a member is not the body's voice, so the bound voice that ends the relation alone is the body, never one of its members.
    Checked by: `formal/causal_kernel/check_body_voice.py` (the kernel's seat model; plant `member_as_body` removes seat.py's clause in a copy loaded in memory).

## Not modelled

- The receipt in a private room is the report under the room key the node keeps for that room: keys are not modelled; a holder is a node.
- A delivery receipt of CC 5.3.3.11 is no receipt for a blob: the model has no delivery receipt row.
- The check that the bytes verify against the digest (CC 5.3.2.11), and every node's keyless check that SHA-256 of `bytes` equals `digest` and its length equals `size`: bytes are never corrupt here, and the row form is one bit.
- The offer's "a file row naming the digest stands": the offer gate reads it, but no plant isolates it, because a node that takes in the erasure record cuts the bytes in the same step and the receive gate refuses as well.
- Which of several failing conditions an offer or a receipt names first: the text names three answers of the offer and three of the receipt; the model's order is one choice.
- How a waiting blob's bytes come again once the sender's receipt is held: the text says only that they are not held while it waits. The model has the sender send them again, so a wait answered `ok` ends held only while the sender still holds the bytes.
- `bytes` is a sealed member, not a blind one, and no fold, verdict or admission reads it beyond its form.
- Chunked files (the row names a stream and never carries `bytes`), streams and heads; an inline file of more than 16,384 bytes as a blob of one leaf.
- `large_row_bytes`: between an offering pair a row of more than 64 KiB rides the unshaped link. Row sizes are not modelled.
- Which link a file uses: the unshaped link wherever one exists, a file in its row on a shaped link only where one end is shaped-only. The model has one link per pair, shaped where an end is shaped-only.
- The served string "This file is too large to access over shaped links".
- The consumer's choice of holder (at most two in parallel, `ContentMiss` and its downweight) and the display's four states beyond the one witness.
- The difference between a withdrawal and a purge: both are one erasure record here, emitted by the author.
- The custody report's own scope rule (it waits for the content it names, and at another scope concludes nothing): `formal/mesh_net` holds the claim's scope.
- That the kernel decides the gates on both sides; the gates here are one definition each.
- A world with a member's node and a shaped-only node together (a, b, s): `ReceiptGate_full.cfg` was stopped unclosed at 9,472,118 states with no violation, and is not a cited run.
- CC 3.1.2.1, a root's grant to a pipeline at federation, in no room, issued by no voice: no model reads a pipeline's grant (`formal/admission` takes it as given).
