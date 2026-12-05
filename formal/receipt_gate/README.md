# `formal/receipt_gate`: no blob moves without a receipt, a small file in its row, and the blind door

TLA+ models of three rules of the text:

- **The receipt gates** ([CC 3.1.3.3](../../constitution/part_3_the_namespace.md#3.1.3.3)). A node offers a blob
  only under a standing file row naming the digest, to a peer in that row's audience, on a plane that allows the
  file's whole size, and while it holds its own `here`; it receives one only under a standing file row, inside the
  audience, and while it holds a `here` by the sender. A blob from a sender in the audience whose `here` is not yet
  held waits, `sender_receipt_pending`, with its bytes not held; the wait ends in the blob held under the
  sender's receipt or in a refusal. A sender outside the audience, or whose `here` is ended, is refused
  `sender_no_receipt`. A receipt counts while held and not ended by its holder's
  withdrawal or by a `none` at the same or a later instant. No gate reads a clock: the 72-hour window is for the
  display and the consumer's choice of holder.
- **A small file in its row** ([CC 3.1.3.4](../../constitution/part_3_the_namespace.md#3.1.3.4),
  [CC 5.4.3](../../constitution/part_5_transport_substrate.md#5.4.3)). A file of at most 16,384 bytes carries its
  bytes in its row and has no blob; a larger one never carries them, and its bytes never cross a shaped link while
  its row does. Erasing a small file drops its whole row, and a node holding the record refuses the row again.
- **The blind door** ([CC 2.6.1.10](../../constitution/part_2_the_grammar.md#2.6.1.10),
  [CC 2.7.1](../../constitution/part_2_the_grammar.md#2.7.1)). A row carrying a blinded member clear is refused
  `blind_member_sealed`; the door reads the caller's statement of each blinded member (absent, blind, clear); no
  fold reads a blinded member, so a node that erased a disclosure and one that holds it agree.

[`RULE.md`](RULE.md) maps each sentence of the text to the run that checks it and lists what is not modelled.
Every configuration and its expected verdict is a row of [`runs.tsv`](runs.tsv): `closes`, or the one property
TLC must report violated (a planted break or a witness).

    bash formal/receipt_gate/run_tlc.sh /path/to/tla2tools.jar       # every row of runs.tsv
    grace-sched run --owner CIRISConstitution -- bash formal/receipt_gate/run_tlc.sh /path/to/tla2tools.jar

| Spec | What it covers |
|---|---|
| `ReceiptGate.tla` | the offer and receive gates, the receipt and its end, the display window no gate reads, the small file's row form and erasure, the plane of a file's bytes; an author, a member's node, a shaped-only node, an honest outsider and a rogue |
| `BlindDoor.tla` | the door's blind check as a function of the caller's statement, and a fold that reads no blinded member, over two nodes that fetch and erase disclosures |

## Runs

TLC 1.7.4 in CI; the counts below are from TLC 2.19 on two workers.

| Configuration | World | Verdict | Distinct states | Time |
|---|---|---|---|---|
| `ReceiptGate_core` | a, b | closes | 184,590 | 32 s |
| `ReceiptGate_plane` | a, s | closes | 2,540 | 1 s |
| `ReceiptGate_plane_live` | a, s, weak fairness on the row's delivery | closes (`Prop_ShapedRowArrives`) | 2,540 | 1 s |
| `ReceiptGate_rogue_t0` | a, x, o, one instant | closes | 9,856 | 1 s |
| `ReceiptGate_rogue` | a, x, o | closes | 1,054,208 | 186 s |
| `ReceiptGate_full` | a, b, s | stopped unclosed, no violation (not in `runs.tsv`) | 9,472,118 found, 3.7 M on the queue | 37 min |
| `BlindDoor_m2` | one row, two blinded members | closes | 617 | 1 s |
| `BlindDoor_i2` | two rows, one blinded member | closes | 4,761 | 1 s |
| `BlindDoor_i2m2` | two rows, two blinded members | closes | 380,689 | 72 s |

Each plant fails its named property within a few hundred to a few thousand states, in under two seconds:

| Plant | The broken rule | Fails |
|---|---|---|
| `offer_no_receipt` | the offer gate does not ask for the node's own receipt | `Inv_OfferUnderReceipt` |
| `withdrawal_ignored` | a withdrawn `here` still counts | `Inv_OfferUnderReceipt` |
| `recv_no_sender_receipt` | the receive gate does not ask for a receipt by the sender | `Inv_RecvUnderReceipt` |
| `none_ignored` | a later `none` by the same holder does not end its `here` | `Inv_RecvUnderReceipt` |
| `gate_reads_clock` | a receipt counts only within the 72-hour window | `Inv_GateClockFree` |
| `small_blob` | a small file is kept as a blob too and the gates are asked | `Inv_NoSmallBlob` |
| `form_unchecked` | the door does not check `bytes` against the bound | `Inv_RowForm` |
| `erase_keeps_bytes` | a node taking in the erasure record keeps a large file's bytes | `Inv_ErasedGone` |
| `readmit_dropped_row` | a node holding the erasure record keeps the small file's row offered again | `Inv_ErasedGone` |
| `recv_no_audience` | the receive gate does not ask for the audience | `Inv_AudienceOnly` |
| `offer_no_audience` | the offer gate does not ask for the audience | `Inv_OfferInAudience` |
| `plane_by_row_length` | the plane of the bytes is decided by the row's encoded length | `Inv_ShapedNoLargeBytes` |
| `large_row_not_shaped` | the row of a large file is kept off shaped links | `Prop_ShapedRowArrives` |
| `door_admits_clear` (BlindDoor) | the door admits a clear blinded member | `Inv_NoClearAdmitted` |
| `door_reads_disclosure` (BlindDoor) | the door reads a held disclosure in place of the caller's statement | `Inv_DoorIsStatement` |
| `fold_reads_blind` (BlindDoor) | the fold counts a row by a blinded member's disclosed value | `Inv_SameVerdict` |

Witnesses, each reported reached: `own_receipt_pending`, `bytes_not_held`, `no_file_row`, `wait_row`,
`unsolicited_blob`, `sender_no_receipt`, `bytes_in_row`; a receipt the display shows as unknown still lets its
holder offer; a receiving node's own `here` lets it offer in turn; a shaped-only node holds the row of a large file;
a blind row admitted at a node that holds its disclosure and one that erased it; a clear row refused.

## Bounds

Two files (one small, one large), two instants, a display window of one instant, one scope whose audience is the
author and the members' nodes. Rows move a class at a time as the sender holds them (a node never holds a later
report of a holder without the earlier ones). The rogue's own store is not judged. A link is shaped where one end
is shaped-only. The blind door: up to two rows and two blinded members, two nodes.

## What a run here does not say

That the bytes verify (they are never corrupt here), how a private room's receipt is keyed, which link a file
uses when a pair holds both, the order of refusals where several conditions fail, chunked files and streams, row
sizes (`large_row_bytes`), and the consumer's choice of holder. [`RULE.md`](RULE.md) lists each.
