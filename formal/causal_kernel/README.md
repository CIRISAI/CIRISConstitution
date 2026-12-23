# `formal/causal_kernel` — the kernel, running

**The point.** `formal/causal_order` proves that what a node concludes is a function of the rows it was
offered, with no rank. This package is that kernel as code, run against every arrival order of small worlds and
against the seventeen cases where the rule tables give two results from one set today.

**The kernel's own models, in place.** The seat rule, the windows, the roster and the attacks are the kernel's
files at `kernel-v0.4.0`, vendored by hash in [`../vendor/kernel`](../vendor/kernel/) (`seat.py`, `window.py`,
`window_adversary.tsv`, `roster.py`, `attacks.py`, `check_rosters.py`), and are not copied here. `kernel_path.py`
puts on the path what those files expect beside them in the kernel's layout (this directory, `../kernel_lib`,
`../roster_fork`); the one file they open by path, `../data/governance_policy.json`, is a link to
`manifests/governance_policy.json`. Every file here that reads standing imports `kernel_path` first.

**The kernel** (`causal_kernel.py`, `cut.py`). A row has a digest, a kind, a signer and the digests it names.
The only order is what rows name.

| Layer | Function | What it reads |
|---|---|---|
| kept | `kept` | the row alone, and whether what it names is kept |
| concluded | `concluded` | the row against its ancestors |
| derived | `wins`, `slot`, `tally`, `reach`, `means`, and the cut | conclusions over a set of rows |

**The cut.** A cut is a row on a slot signed by whoever may conclude that slot. Once a cut counts, the rows on
its slot that are concurrent with it do not count. Rows in its past stand, and rows that name it are judged at
the head they name. A removal is a cut on a key. A deciding row is a cut on a contest. Two concurrent cuts on
one slot that say different things contest each other, and neither counts until a row names both.

**What is checked** (`check.py`, `check_cut.py`).

- Every set of up to six rows from two pools, in every arrival order: 6,606 sets, 2,182,671 orders, one answer
  each. Renaming the digests renames the answers and changes nothing else.
- Six statements of `formal/causal_order` as properties, each with a mutation that must be caught: the
  conclusion layer is final; a new row reaches only itself, its descendants and concurrent conflicts; only a
  removal stops a row counting; only a withdrawal removes meaning; a row first held after a removal never
  counts; a row with no path to the reader concludes nothing for it.
- The seventeen cases of `formal/derivation/order/witnesses.tsv`: one result in every order here, two results
  when judged on arrival. `witness_runs.tsv` records each run and what the adversary in it gains.
- Under the cut: 4,898 sets in 440,291 orders, one answer each. After a counting cut is on a slot, no row by
  a key that may not cut that slot changed it.

**Standing, windows, copying and keys** (the vendored `seat.py` and `window.py`; `roles.py`, `route.py`,
`keyplane.py`, checked by `check_lock.py`).

- **The seat.** An offer and an acceptance, with the conferrer as one parameter. 4,246 sets in 637,860 arrival
  orders, one answer each. A duty seat stands only on a member, so each fixture that confers a duty admits its
  holder first. `role_shapes.tsv` writes the 22 role names of the tables as parameters of three
  shapes; 219 instance checks pass. Over a community the founding record seats duty holders, who are equals
  (CC 4.5.4): a duty seat is conferred by a strict majority of them or by the lone holder, and withdrawn by a
  strict majority of the others, never on fewer than two voices.
- **The window.** A receipt, a landing, and three rules for an answer concurrent with the landing, run against
  the kernel's five windows. The vendored `window_adversary.tsv` is the table, and the check holds its own run to
  it byte for byte: recount breaks none of 71 checks.
- **Copying as need.** A party given only its routed rows concludes the same as one given everything; a
  stranger is routed nothing.
- **A writer's keys.** The key plane re-read from rows on the writer's own chain agrees with
  `formal/key_plane` on 402,950 comparisons.

**Attacked** (the vendored `attacks.py`; `check_attacks.py`, `attack_expected.tsv`, `checkpoint.py`). Thirty-four attacks,
thirty-three from the published failures of comparable systems, each with the class it must fall in: the attacker gains
nothing, the limit is one `formal/KERNEL.md` states, or the scenario cannot be expressed here. The check fails
if any attack gains what is not conceded, or if any scenario gives two answers in two arrival orders.

`checkpoint.py` holds two rules that are part of the kernel, a counted row counting only if what it is built on
counts and a reader's own acknowledged line, and one that is not: a counted row leaving behind acts that name
only older heads. That one is off unless asked for, and the attacks run it both ways to show why. It makes the
longer line win.

**A private room seats voices** (`roomkey.py`, `check_roomkey.py`). A community declares its membership private
or public. A private room's roster seats a voice, a small counted roster of room keys made for that room, and
every row of the room is signed under a room key. That a voice is a given person's is a binding: never a row,
made for one addressee, opened against a commitment on the key's seat row. The kernel is not changed.

- Every named answer for a room of 34 rows is the same over voices as over identity keys: 691 sets of rows,
  22,468 answers in two arrival orders, none differ. A reader that breaks a tie by key name is caught.
- A tally over voices equals the count of persons in each of 1,728 ways for devices to vote. A count of keys is
  wrong in 1,216 of them.
- Five ways to make the binding. The planned one, two encapsulations and no signature, is forged by 0 of 180
  coalitions and lets 0 of 14 prove anything outside. An identity signature lets 14 of 14.
- A count of persons is missing at a node for exactly the bindings it lacks: 20,736 pairs of nodes, none that
  hold every binding disagree. Without the commitment two members make honest nodes count differently in 108 of
  243 votes. With it none do, and the node told otherwise waits and names the key.
- Under identity keys a carried reply proves all four members. Under room keys none of 657 sets of rows of the
  room proves or names a person.
- Detection in a private room: the detector's seat is conferred inside the room by the act that enables the
  list, the owner-binding of the node's room key is a row of the room, and the record names no person.
- The declaration: an absent member reads public, a self room and a family are seated by identity keys, and no
  sequence of later declarations takes a room from public to private.

The verdicts on the binding are symbolic: a fact has a set of parties able to make it, and a party is
convinced when nobody else but the person could have. Nothing here is proved in Lean. The check prints ten
limits and marks each as run or as stated from outside the model.

**One roster, five instances** (the vendored `roster.py` and `check_rosters.py`; `roster_expected.tsv`, run by
`kernel_path.py check_rosters`). A person's keys, a
voice's room keys, a room, the accord and an infrastructure community run on one mechanism: a lineage of counted
versions, each naming the head it extends. The instances differ by parameters read from the policy table and the
text. The check runs 92 properties that each instance's own model or text claims, over every arrival order up to
a cap of 400, each with a deliberate break that must be caught. Nothing here is proved in Lean. The plain
mechanism was wrong in four places, and a stated parameter restores each:

- One signature removed a member under a one-voice protocol. The floor of two voices now sits under every protocol.
- An invitation by one member never seated anyone. The joiner's own yes now counts toward the window's floor.
- A member who left was seated again on its old acceptance. An acceptance is spent once its key has left. The
  text says a key is not seated twice; "once it has left" is this model's reading.
- An agent's self roster ran the person's lone path. That path is for a person's roster only.

Two limits. The accord's rule that a removed holder no longer fires needs a latch at the node's receipt, which
reads arrival order and is not a function of the rows. The parameters for removing a key from a voice are
guessed, since the text states only how a voice's keys are seated.

**One door, every policy row and clock** (`door.py`, `check_door.py`, `doors.tsv`, `door_expected.tsv`). The
door is the window of the vendored `window.py` with its parameters named: who opens, who answers, the answer kinds, the
length, the clauses read at once or at the close, whether a late answer counts, the target's silence and who
concludes. All eighteen policy rows are built from their own cells, and further instances cover ten clocks and a deferral's own end.
`doors.tsv` holds one row for each instance, with a column for what the tables do not state. Twelve instances
read who concludes, with which row and whether a late answer counts from the `land` entries of
`manifests/reactions.json`, and nine read from its `while` entries whether the opening row is in force while its
window is open. The check records 265 verdicts and exits on any difference, any break that is not caught and any difference between
arrival orders. Rooms are of three and four keys. Nothing here is proved in Lean.

**Two notions of time** (`check_time.py`, `time_expected.tsv`). A row's own stated end, and a window with a
landing. The check builds 86 worlds of two rows and looks for two worlds that the two notions and the naming
cannot tell apart and that a reading sends to different results. Six readings are covered. Two need an instant
as written and have a replacement. Two are not covered and are recorded with their witnesses: a cosignature
attached against the node's clock at first receipt, and a session held by the earliest claimed instant.

**A shape for every family** (`check_shapes.py`, `claim.py`, `shapes_expected.tsv`, and the table
`formal/derivation/family_shapes.tsv`). Each of the 186 families is run as an instance of its shape, with every
parameter traced to a table cell or a quoted sentence and each quote checked against the section it cites.
`claim.py` states a claim and content over the kernel's layers. The check also removes the shapes in three
orders and records which survive. Three made-up families that fit no shape must be reported as not fitting.

**A key's own end** (`key_end.py`, `check_key_end.py`, `key_end_expected.tsv`). A `node` or `agent` key record
states its own end, at most `key_record_max_secs` after its `asserted_at`, read from the record alone. A key is
live while one of its own records covers now, renewal is a further record of the key, and rotation is the next
key's record carrying the old key's signature. A row lapses when its key has ended and no row that has not
lapsed has it in its past. Only the key's own revocation ends its liveness: the owner's revocation ends the
owner-binding's standing and the seating roster's removal ends the seat, and neither moves liveness. The check reads
twelve properties over 9,450 generated worlds at six instants in eight
arrival orders each, with a plant per property that must be caught. It runs six candidate readings of "renewed
in time", the class condition read from the record and from an owner-binding, twelve attacks in every arrival
order of up to seven rows, and the store's steady state from stated rates. Nothing here is measured. Whoever
holds an ended key's private half can revive it, and that is recorded as conceded. K-ISS: a statement counts as
the `iss` it states only if its key is `iss`'s genesis key or reached from it by rotations, each carrying its
predecessor's statement made inside the predecessor's record; a renewal does not move the chain, and a link its
predecessor signed at or after its own `revoked_after` does not stand. A key a counted genesis bundle seats for `iss`
counts too (a recovery), until a later counted bundle no longer seats it; whether a bundle is counted is the accord
model's answer, taken as given. Two rival rotations hand on nothing until a rotation names both, and a rival counts
only where it concluded (it names a valid record of the predecessor covering its own instant). A record covers
`vf <= t < vu`. A rotation or occurrence that lacks a voice waits for it. A fourth way: a live, admitted, not evicted
occurrence of `iss` binds the key, never a node or agent key under a person's identity. Step 8's occurrence arms
(`occurrence_answer`): a held occurrence of `iss` binding the key that does not cover the statement refutes nothing
and the statement waits; the statement is Invalid, `kid_not_of_iss`, where such an occurrence is evicted by a
concluded eviction, the statement is after it and no later occurrence binding the key is held; an occurrence of
another identity refutes nothing. Where no held row would link the key to `iss`, the statement waits on an occurrence of
`iss` (`unlinked_answer`): a record of the key under another identity refutes nothing. Forty-six scenarios run in every arrival order with each chain row withheld in
turn (it waits), against verdicts written by hand, and twenty-two plants are caught: any held key accepted, a record
of another identity accepted, a rotation without the predecessor's statement accepted, a rotated successor refused,
a link after the predecessor's own revocation kept, a key seated only by a bundle not counted accepted, a seat a later
counted bundle ended kept, a rotation with a rival handing on, an uncovered rival blocking a rotation, a record's end
read as covered, the occurrence way skipped, an occurrence accepted whatever its signer, an evicted occurrence kept,
an eviction it cannot resolve counted, an eviction without proof kept, an agent key accepted under a person, an
occurrence admitted without the bound key's own voice, an occurrence that does not cover the statement refuting it,
a statement after a concluded eviction left waiting, a later occurrence not read, and an evicted occurrence of
another identity refuting, and a record of the key under another identity refuting. "After the eviction" and "a later occurrence" are run two ways, by instants (the
default) and by what the rows name; the two disagree on three scenarios, recorded as `of_iss_reading` lines. Under
both, a statement made inside an occurrence before its eviction waits once the eviction is held, since an evicted
occurrence binds nothing.

**A member is not the body's voice** (`check_body_voice.py`). CC 2.7.5: where a body places a duty its consent is
a count, and the bound voice that ends the relation alone is the body, never one of its members. Read by the
kernel's seat model in place: a duty conferred by the duty holders' count and an admission by the room's count
stand after a lone withdrawal by the member who signed the row or one who cosigned it, and end at the holder's own
withdrawal, in every arrival order. The plant `member_as_body` replaces the clause of `seat.py` that keeps the
signer of a counted row from ending it alone (in a copy loaded in memory; the vendored file is not touched), and
three cases change.

**Checkpoint and purge** (`purge.py`, `check_purge.py`, `purge_expected.tsv`). Answers are indexed by head: whether an
act counts at the head it names, and whether it is still in force at a later head. A node signs a checkpoint under
its own key and keeps each row whole or as a stub: the digest, the digests it names, the fields a rule reads and its
conclusion. Where an act's count at its own head is final (settled by receipts, or, for this node only, at a head
older than one it has acknowledged) the stub keeps that answer and its receipts and same-head cuts are dropped;
every other act keeps them whole. A window opener keeps the instant the node first held it, and a row under a duty
of CC 2.7.10's list keeps its bytes. Over nine histories, every extension of each history's pool is offered to the
purged store, and again after a second purge part way through, at each `now`: 200 replays under each reading of the
reader's line, and every answer equals the answer with nothing purged. The broad reading (the rule) keeps 12 rows
whole and 36 as stubs; the narrow reading keeps 16 whole and 32 as stubs. Eight plants are caught, among them the
one-say rule switched off. The check also records that `checkpoint.py` voids, for a reader, a counted act on an
older head that is not a roster version. This is a run over a model the authors wrote, at a bound of four late rows.

**What it shows that the proof does not.**

- Only the conclusion layer is final. A slot, a count and a roster are functions of the rows, and a later row by
  a key with standing on that slot can still change them.
- Two cuts by keys of equal standing that undo each other stay contested. What settles it is a voice the other
  cannot remove, which is a property of the count and not of the cut.
- A window closing unopposed and the lapse of an unconfirmed halt are not expressible from rows.
- A merge of roster tips is written here and is not in the shared library.

Run: `python3 -I formal/causal_kernel/check.py` (add `--bound 5` for a short run),
`python3 -I formal/causal_kernel/check_cut.py`, `python3 -I formal/causal_kernel/check_lock.py`,
`python3 -I formal/causal_kernel/check_attacks.py`, `python3 -I formal/causal_kernel/check_roomkey.py` and
`python3 -I formal/causal_kernel/kernel_path.py check_rosters`, `python3 -I formal/causal_kernel/check_door.py` , `python3 -I formal/causal_kernel/check_time.py` `python3 -I formal/causal_kernel/check_shapes.py` `python3 -I formal/causal_kernel/check_key_end.py` `python3 -I formal/causal_kernel/check_body_voice.py` and `python3 -I formal/causal_kernel/check_purge.py`
