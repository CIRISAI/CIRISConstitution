# Suite churn: rotating the mesh to another algorithm suite

TLA+ models of how the mesh moves from one algorithm suite to another while an adversary breaks the
old one ([CC 2.6.1.13](../../constitution/part_2_the_grammar.md#2.6.1.13)). A suite is an algorithm
identifier of one kind (signature, key exchange, digest) made of one or more schemes; a statement, wrap or
digest under it falls only when every scheme of it is broken. Suites are abstract: the models name no
algorithm.

[`RULE.md`](RULE.md) is the rule: 34 numbered sentences, each followed by the configurations that check
it at stated bounds and the planted break that fails it, then the costs and what is not modelled. The
section of the Constitution states the same sentences. Anything the rule does not state fails closed.

| Spec | What it covers |
|---|---|
| `SigChurn.tla` | the suites in force read from the charter, the add, the reader that is behind, the lineage and its holders, recovery commitments |
| `LineChurn.tla` | the lineage across a retirement: adversary seats that speak, forged bundles and forged joins, rival retirements, the acknowledged line, sticky retirement, a retirement that joins every tip, selection by a quorum of head logs, M of N |
| `KeyStand.tla` | who a person's key is after a retirement without a commitment: serve-seat logs at quorum Q, lying and withholding seats, the receipt target R, voids, revocations, a thief, a dormant person |
| `RowChurn.tla` | rows and grants across a retirement: the checkpoint the retirement cites, first-rotation proofs, removals, re-attested grants |
| `DigestChurn.tla` | digest forms: references, row and object ids, identity references, the genesis anchor; pinning under the kept form |
| `KexChurn.tla` | key-exchange suites: which suite a wrap and a link may use, fail-secure exclusion, replay of an old occurrence, what is read after a break |
| `TwoKey.tla`, `ThreeKey.tla` | recovery from a stolen key by the identity's roster; `ThreeKey` has its two witnesses only |
| `attack/r3` to `attack/r6` | the kernel's models, run as given: the committed tier (`KeyCommit`, `KeyCommit2`), the count rule, the chain of rotations, roster evictions, grants and removals |

Every configuration and its expected verdict is a row of [`runs.tsv`](runs.tsv): `closes`, or the one
property TLC must report violated (a planted break or a witness).

    bash formal/suite_churn/run_tlc.sh /path/to/tla2tools.jar             # every row of runs.tsv
    CITED=1 bash formal/suite_churn/run_tlc.sh /path/to/tla2tools.jar     # the rows RULE.md cites

TLC 1.7.4. The full run takes several hours on a small machine; the cited rows are the ones the
continuous build runs.

## The transition plan

[`transitions.tsv`](transitions.tsv) holds one row for each cryptographic operation the design uses:
signatures, key exchanges, digests, keyed digests, AEADs, key derivations, commitments and trees, and the
outside standards the mesh carries as evidence. The plan's bar is that each move is workable and each present
state defensible; nothing in it is built. So every row answers two questions in its own cells: how the
operation would move (the handle, and what a move strands and what re-anchors it), and why its present state
is defensible until it does (the defence: what a break gives, to whom, for how long, and what bounds it).
Each row also states the algorithm today, where the wire names it, which component owns it, whether its
handle is the suites reading, the model and property here that check the move, the sections of the Parts
that state it, the reason the text gives for an exception, and one action:

- `move_scheduled`: a move with a design, a model and a scripted sequence ending at a stated stop.
- `move_now`: a classical-only signature to be put under the composite before the mesh rolls. The row lists
  the candidate ways to move it with their costs, and chooses none.
- `planned`: the move is workable by the row's handle.
- `contained`: a classical-only signature accepted live only, which carries nothing into the record.
- `external`: another party fixes the algorithm; the mesh reads it as evidence inside a composite-signed row.
- `remove`: the operation leaves the text.
- `gap`: the sources give no route; the row's stranded cell gives the one sentence of text that would close it.

The suites reading is the handle of every row whose `depends_on` is `suites_reading`: an accessor on the
bundle, the suites in force as those of the newest bundle every head descends from (a tip alone adds or
retires nothing), a door predicate over kind and algorithm, and a recovery comparison.

`tools/check_pqc_transitions.py` reads the table and fails on an empty cell, a value outside a column's
vocabulary, a `model` cell whose file is absent here or whose property that file does not define, a `text`
cell or quote that cites a section the Parts do not head, and an exception quote that does not stand in the
section it cites. A text cell marks `pending` a sentence not yet merged, and a model cell `pending:kernel` a
model the kernel holds. The checker also holds the plan's own rules: a classical-only signature is
scheduled, moved now, contained, external or removed; only a `move_now` row lists candidates; a row with no
handle is a `gap` or `external`, and a `gap` carries the sentence that would close it; and no cell but a
quote asks for anything to be built. A cell no source states reads `unknown`, and the checker counts those
cells.

    python3 tools/check_pqc_transitions.py

### State of the plan

The table holds 78 operations: 2 scheduled moves (the MLS move to a second suite whose leaf signature is the
composite, reached by a successor group and ending at its stop; and the trace seal's move to the one
composite), 1 move now (receipts from services the charter does not list, whose weight is the steward's
open decision), 60 planned, 3 contained (the media chunk trailer, the backlog stamp, and MLS leaf
signatures at the roll), 7 external, 1 removed (the outbound HTTP signature export) and 4 gaps. The gaps are
the digests the text never defines (census, election, ledger, tombstone, detection and checkpoint digests),
the witness-chain cover leaf, the device-join matching code, and the tomb and audit-trail seals. What a later
model lane would check, beyond the models here: the signatures outside rows (receipts, the stream key
binding, the substrate objects, the skill manifest, the trace seal, the hardware-token holder, the request
proof); the key exchanges beyond the wrap and the link settle (binding confirmation, sealed envelope, Welcome,
link frame seal, seed derivations, the MLS group schedule, the onion); the ids a digest move renames (key
names, seat commitments, room, group and stream ids, link, pairing, recipient, call and fragment ids, the
read-aloud fingerprint, the member tree); the trees (stream roots, the transparency log, Part 6); the store's
re-keying; the digests moved by a form or format (disclosures, build manifest, FedCode, canonical subjects,
trace digests, scope privacy); and the symmetric seals and derivations. The MLS move's model is the kernel's
commit model.

## Bounds

Three to five serve seats, Q a strict majority, one or two lying seats, up to two withholding seats;
up to eight bundles and four forged; up to three readers; two or three persons; at most three
generations of committed rotation. The removal order against a re-attestation is run at one log.

## What the models do not cover

The rule's "Not modelled" list, and:
- the transit handshake's bytes and the substrate objects of Part 6;
- readers' clocks: the models take the true instant, and a reader whose clock is wrong is not modelled;
- liveness beyond the stated keeping properties: a refused honest row arriving later is checked as
  "admitted once the reader holds the add and the software", not as a fairness property.
